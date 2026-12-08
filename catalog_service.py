# catalog_service.py - שכבת הלוגיקה העסקית (Service Layer) של הקטלוג
#
# עד step-1 הקונטרולר list_courses תמחר בעצמו (בחר אסטרטגיה, חישב מחיר, עיצב דרישות קדם).
# זו לוגיקה עסקית: "כמה דנה משלמת על Algorithms?". היא לא קשורה ל-HTTP,
# ולכן היא עוברת לכאן. השירות לא יודע מה זה Flask, request או JSON.
from dataclasses import dataclass

from pricing_policy import choose_pricing_strategy
from services import CourseService
from student import Student


@dataclass(frozen=True)
class PricedCourse:
    id: str
    name: str
    prereqs: list[str]
    prereqs_text: str
    price: float
    final_price: float


class CatalogService:
    def __init__(self, courses: CourseService, pricing_policy=choose_pricing_strategy):
        self._courses = courses             # DI: הקטלוג (שמדבר עם Repository)
        self._policy = pricing_policy       # DI: מדיניות ההנחות (אותה מדיניות כמו בעגלה)

    def departments(self) -> list[str]:
        return self._courses.get_departments()

    def price_list(self, dept: str, student: Student | None = None) -> list[PricedCourse] | None:
        """הקורסים של מחלקה, כל אחד עם המחיר שהסטודנט ישלם. מחלקה לא קיימת -> None."""
        courses = self._courses.find_courses_by_dept(dept)
        if courses is None:
            return None
        strategy = self._policy(student, dept) if student else None
        return [
            PricedCourse(
                id=course["id"],
                name=course["name"],
                prereqs=course["prereqs"],
                prereqs_text=self._courses.get_formatted_prereqs(course),
                price=float(course["price"]),
                final_price=float(self._courses.calculate_price(strategy, course["price"])
                                  if strategy else course["price"]),
            )
            for course in courses
        ]
