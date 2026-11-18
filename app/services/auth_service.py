from functools import wraps
from datetime import datetime, timezone, timedelta
import jwt
from flask import request, current_app
from app.extensions import db
from app.models.user import User
from app.repositories.database_repository import UserRepository, AuditLogRepository
from app.utils.response_handler import error_response


class AuthService:
    """Service handling user authentication and JWT token lifecycle."""

    @staticmethod
    def generate_token(user):
        """Generate JWT access token for authenticated user."""
        expires_hours = current_app.config.get("JWT_ACCESS_TOKEN_EXPIRES_HOURS", 24)
        expiration = datetime.now(timezone.utc) + timedelta(hours=expires_hours)
        payload = {
            "sub": str(user.id),
            "username": user.username,
            "role": user.role,
            "email": user.email,
            "exp": expiration,
            "iat": datetime.now(timezone.utc)
        }
        secret = current_app.config.get("JWT_SECRET_KEY", current_app.config["SECRET_KEY"])
        token = jwt.encode(payload, secret, algorithm="HS256")
        return token, expiration

    @staticmethod
    def decode_token(token):
        """Decode and validate a JWT access token."""
        secret = current_app.config.get("JWT_SECRET_KEY", current_app.config["SECRET_KEY"])
        try:
            payload = jwt.decode(token, secret, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    @staticmethod
    def authenticate(username_or_email, password, ip_address=None):
        """Verify user credentials and generate authentication token."""
        user = UserRepository.get_by_username(username_or_email) or UserRepository.get_by_email(username_or_email)
        if not user or not user.is_active or not user.check_password(password):
            return None, "Invalid username or password"

        token, expires_at = AuthService.generate_token(user)

        AuditLogRepository.log(
            user_id=user.username,
            action="USER_LOGIN",
            entity="User",
            entity_id=user.id,
            description=f"User {user.username} logged in successfully",
            ip_address=ip_address
        )

        return {
            "token": token,
            "expires_at": expires_at.isoformat(),
            "user": user.to_dict()
        }, None

    @staticmethod
    def register_user(username, email, password, role="HR", creator_id="SYSTEM"):
        """Register a new system user with hashed password."""
        if UserRepository.get_by_username(username):
            return None, f"Username '{username}' is already taken"
        if UserRepository.get_by_email(email):
            return None, f"Email '{email}' is already registered"

        allowed_roles = {"ADMIN", "HR", "EMPLOYEE"}
        if role.upper() not in allowed_roles:
            return None, f"Invalid role '{role}'. Allowed: {', '.join(allowed_roles)}"

        user = User(
            username=username.strip(),
            email=email.strip().lower(),
            role=role.upper()
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        AuditLogRepository.log(
            user_id=creator_id,
            action="USER_REGISTERED",
            entity="User",
            entity_id=user.id,
            description=f"Registered new user {username} with role {role.upper()}"
        )

        return user, None


def token_required(f):
    """Decorator to require and validate Bearer token in request header."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return error_response(
                message="Authentication token is missing in Authorization header",
                error_code="UNAUTHORIZED",
                status_code=401
            )

        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return error_response(
                message="Authorization header format must be: Bearer <token>",
                error_code="UNAUTHORIZED",
                status_code=401
            )

        token = parts[1]
        payload = AuthService.decode_token(token)
        if not payload:
            return error_response(
                message="Token is invalid or has expired",
                error_code="TOKEN_EXPIRED_OR_INVALID",
                status_code=401
            )

        try:
            user_id = int(payload["sub"])
        except (ValueError, TypeError):
            user_id = payload["sub"]

        user = UserRepository.get_by_id(user_id)
        if not user or not user.is_active:
            return error_response(
                message="User account is inactive or not found",
                error_code="UNAUTHORIZED",
                status_code=401
            )

        # Attach authenticated user to request context
        request.current_user = user
        return f(*args, **kwargs)
    return decorated


def roles_required(*roles):
    """Decorator to enforce role-based access control (e.g. ADMIN, HR)."""
    def decorator(f):
        @wraps(f)
        @token_required
        def decorated_function(*args, **kwargs):
            user = getattr(request, "current_user", None)
            if not user or user.role not in [r.upper() for r in roles]:
                return error_response(
                    message=f"Access forbidden: Insufficient role permissions. Required: {', '.join(roles)}",
                    error_code="FORBIDDEN",
                    status_code=403
                )
            return f(*args, **kwargs)
        return decorated_function
    return decorator
