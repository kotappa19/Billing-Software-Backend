import json
from typing import Any, Dict, List, Union
from datetime import datetime
from decimal import Decimal

def safe_serialize(obj: Any) -> Union[str, int, float, bool, List, Dict, None]:
    """
    Safely serialize an object for JSON response.
    Handles common non-JSON-serializable types.
    """
    if obj is None:
        return None
    elif isinstance(obj, (str, int, float, bool)):
        return obj
    elif isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, list):
        return [safe_serialize(item) for item in obj]
    elif isinstance(obj, dict):
        return {key: safe_serialize(value) for key, value in obj.items()}
    elif hasattr(obj, '__dict__'):
        # For objects with __dict__ attribute
        return safe_serialize(obj.__dict__)
    else:
        # For any other type, convert to string
        return str(obj)

def clean_validation_errors(errors: List[Dict]) -> List[Dict]:
    """
    Clean and serialize Pydantic validation errors for JSON response.
    """
    cleaned_errors = []
    for error in errors:
        cleaned_error = {
            "loc": error.get("loc", []),
            "msg": str(error.get("msg", "")),
            "type": error.get("type", "")
        }
        # Handle any nested objects in the error
        if "ctx" in error:
            cleaned_error["ctx"] = safe_serialize(error["ctx"])
        cleaned_errors.append(cleaned_error)
    return cleaned_errors 