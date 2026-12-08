# decorators.py - Cross-Cutting Concerns: דברים שכל הנתיבים צריכים, ואף אחד מהם לא "שייך" לנתיב
#
# Decorator בפייתון = פונקציה שמקבלת פונקציה ומחזירה פונקציה חדשה שעוטפת אותה:
#     עושה משהו לפני -> קוראת למקורית (או לא!) -> עושה משהו אחרי
#
#     @log_request            זה בדיוק:   add_to_cart = log_request(add_to_cart)
#     def add_to_cart(...):
#
# זה אותו רעיון כמו תבנית Decorator של GoF: עוטף עם אותו "ממשק" (כאן: אותה חתימה), ומוסיף התנהגות.
import json
import logging
import time
from functools import wraps

from flask import jsonify, make_response, request

log = logging.getLogger("studenthub")


def log_request(view):
    """רושם ללוג: מתודה, נתיב, קוד סטטוס, וכמה זמן לקח. הנתיב עצמו לא יודע שזה קורה."""
    @wraps(view)    # בלי זה כל הנתיבים ייקראו "wrapper", ו-Flask יסרב לרשום שניים עם אותו שם
    def wrapper(*args, **kwargs):
        start = time.perf_counter()                         # 1. לפני
        response = make_response(view(*args, **kwargs))     # 2. המקורית. make_response: (body, 201) -> Response
        ms = (time.perf_counter() - start) * 1000           # 3. אחרי
        log.info("%s %s -> %s (%.1f ms)", request.method, request.full_path.rstrip("?"),
                 response.status_code, ms)
        return response
    return wrapper


def require_json(*fields):
    """Decorator עם פרמטרים: @require_json("course_id").

    שלוש קומות: require_json(fields) מחזירה decorator, שמקבל view ומחזיר wrapper.
    אם הגוף אינו אובייקט JSON עם כל השדות -> 400, והנתיב בכלל לא רץ.
    """
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            body = request.get_json(silent=True)    # silent: גוף שאינו JSON -> None, ולא חריגה
            if not isinstance(body, dict) or any(field not in body for field in fields):
                example = json.dumps({field: "..." for field in fields})
                return jsonify({"error": f"Body must be JSON like {example}"}), 400
            return view(*args, **kwargs)
        return wrapper
    return decorator
