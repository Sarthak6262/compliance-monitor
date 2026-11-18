from flask import jsonify


def success_response(data=None, message="Success", status_code=200):
    """
    Standard successful JSON API response.
    """
    payload = {
        "success": True,
        "message": message,
        "data": data
    }
    return jsonify(payload), status_code


def error_response(message="An error occurred", error_code="INTERNAL_ERROR", details=None, status_code=500):
    """
    Standard error JSON API response.
    """
    payload = {
        "success": False,
        "message": message,
        "error_code": error_code,
        "details": details
    }
    return jsonify(payload), status_code


def paginated_response(items, total, page, per_page, message="Records retrieved successfully", status_code=200):
    """
    Standard paginated list response with metadata.
    """
    total_pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    payload = {
        "success": True,
        "message": message,
        "data": items,
        "pagination": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
    }
    return jsonify(payload), status_code
