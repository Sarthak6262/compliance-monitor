import os
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png"}

# Signatures (Magic bytes) for allowed formats
FILE_SIGNATURES = {
    "pdf": [b"%PDF-"],
    "png": [b"\x89PNG\r\n\x1a\n"],
    "jpg": [b"\xff\xd8\xff"],
    "jpeg": [b"\xff\xd8\xff"],
}


class FileValidationError(Exception):
    """Custom exception raised when file validation fails."""
    pass


def get_file_extension(filename):
    """Extract lowercase file extension without dot."""
    if not filename or "." not in filename:
        return ""
    return filename.rsplit(".", 1)[1].lower()


def is_allowed_extension(filename):
    """Check if file has an allowed extension."""
    ext = get_file_extension(filename)
    return ext in ALLOWED_EXTENSIONS


def validate_file_content(file_stream, expected_ext):
    """
    Validate that the stream's magic bytes match the expected extension.
    Resets the stream pointer to 0 after inspection.
    """
    ext = expected_ext.lower()
    signatures = FILE_SIGNATURES.get(ext)
    if not signatures:
        return False

    header = file_stream.read(16)
    file_stream.seek(0)  # Always reset stream

    for sig in signatures:
        if header.startswith(sig):
            return True
    return False


def ensure_employee_directory(base_upload_dir, employee_id):
    """
    Create and verify safe employee-specific directory.
    Prevents path traversal outside base_upload_dir.
    """
    safe_emp_id = secure_filename(str(employee_id).strip())
    if not safe_emp_id:
        raise FileValidationError("Invalid employee identifier for directory creation.")

    base_path = Path(base_upload_dir).resolve()
    target_path = (base_path / safe_emp_id).resolve()

    # Confine to base_path
    if not str(target_path).startswith(str(base_path)):
        raise FileValidationError("Path traversal detected in employee directory.")

    target_path.mkdir(parents=True, exist_ok=True)
    return target_path


def save_employee_file(file_storage, base_upload_dir, employee_id, max_size_bytes=16 * 1024 * 1024):
    """
    Validate, safely name, and store an uploaded employee document.

    Returns dict containing:
    - original_filename: Sanitized original name
    - stored_filename: Server-side unique filename (UUID + ext)
    - relative_path: Relative storage path (safe for DB, e.g. 'EMP1001/uuid.pdf')
    - file_extension: Lowercase extension
    - file_size: Size in bytes
    """
    if not file_storage or not file_storage.filename:
        raise FileValidationError("No file was provided in the upload request.")

    original_filename = secure_filename(file_storage.filename)
    if not original_filename:
        raise FileValidationError("The provided filename is invalid.")

    ext = get_file_extension(original_filename)
    if ext not in ALLOWED_EXTENSIONS:
        raise FileValidationError(
            f"File format '.{ext}' is not supported. Allowed formats: {', '.join(sorted(ALLOWED_EXTENSIONS)).upper()}"
        )

    # Validate Magic Bytes / File Content
    if not validate_file_content(file_storage.stream, ext):
        raise FileValidationError(
            f"File content does not match declared extension '.{ext}'. Upload rejected."
        )

    # Check file size (read length by seeking to end)
    file_storage.stream.seek(0, os.SEEK_END)
    file_size = file_storage.stream.tell()
    file_storage.stream.seek(0)  # Reset pointer

    if file_size > max_size_bytes:
        raise FileValidationError(
            f"File size ({file_size / (1024 * 1024):.2f} MB) exceeds maximum allowed ({max_size_bytes / (1024 * 1024):.2f} MB)."
        )

    if file_size == 0:
        raise FileValidationError("Uploaded file is empty (0 bytes).")

    # Generate secure, random server filename
    unique_name = f"{uuid.uuid4().hex}.{ext}"

    # Get employee directory safely
    emp_dir = ensure_employee_directory(base_upload_dir, employee_id)
    dest_path = emp_dir / unique_name

    # Save to disk
    file_storage.save(str(dest_path))

    safe_emp_id = secure_filename(str(employee_id).strip())
    # Database stores relative path only (e.g. "EMP1001/uuid.pdf")
    relative_path = f"{safe_emp_id}/{unique_name}"

    return {
        "original_filename": original_filename,
        "stored_filename": unique_name,
        "relative_path": relative_path,
        "file_extension": ext.upper(),
        "file_size": file_size
    }
