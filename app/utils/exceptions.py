"""
Custom Application Exceptions for the Enterprise Employee Document & Compliance System.
Provides domain-specific exceptions for clean error identification and handling.
"""


class EnterpriseException(Exception):
    """Base exception for all enterprise application domain errors."""
    def __init__(self, message, error_code=None, status_code=400):
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.__class__.__name__
        self.status_code = status_code


class EmployeeNotFoundError(EnterpriseException):
    """Raised when an employee record cannot be found."""
    def __init__(self, message="Employee not found", error_code="EMPLOYEE_NOT_FOUND"):
        super().__init__(message, error_code, status_code=404)


class DocumentNotFoundError(EnterpriseException):
    """Raised when a document record cannot be found."""
    def __init__(self, message="Document not found", error_code="DOCUMENT_NOT_FOUND"):
        super().__init__(message, error_code, status_code=404)


class DocumentTypeNotFoundError(EnterpriseException):
    """Raised when a document type cannot be found."""
    def __init__(self, message="Document type not found", error_code="DOCUMENT_TYPE_NOT_FOUND"):
        super().__init__(message, error_code, status_code=404)


class DuplicateDocumentError(EnterpriseException):
    """Raised when a duplicate document submission is rejected."""
    def __init__(self, message="Duplicate document submission", error_code="DUPLICATE_DOCUMENT"):
        super().__init__(message, error_code, status_code=409)


class ExpiredDocumentError(EnterpriseException):
    """Raised when an expired document is submitted or processed."""
    def __init__(self, message="Document has expired", error_code="DOCUMENT_EXPIRED"):
        super().__init__(message, error_code, status_code=400)


class UnauthorizedActionError(EnterpriseException):
    """Raised when an unauthorized role-based action is attempted."""
    def __init__(self, message="Unauthorized action", error_code="UNAUTHORIZED_ACTION"):
        super().__init__(message, error_code, status_code=403)


class ComplianceCalculationError(EnterpriseException):
    """Raised when compliance scoring fails."""
    def __init__(self, message="Compliance calculation error", error_code="COMPLIANCE_ERROR"):
        super().__init__(message, error_code, status_code=500)
