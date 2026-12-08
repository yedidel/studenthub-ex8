# repositories.py - שכבת הגישה לנתונים (Data Access Layer)
#
# Repository = "אוסף של אובייקטים" שמסתיר איפה ואיך הם שמורים.
# מי שמשתמש בו (CourseService) שואל "תן לי את הקורסים של cs", ולא יודע אם התשובה הגיעה
# מ-dict בזיכרון, מקובץ, מ-SQLite או משרת אחר.
#
# החוזה (Protocol, כמו ICourseView במעבדה 6): כל מחלקה עם אותן מתודות "היא" Repository,
# גם בלי לרשת. בבדיקות (test_repositories.py) כל מימוש חייב לעבור את אותן בדיקות חוזה.
from typing import Protocol

from student import Student


# ---------- קורסים ----------
class ICourseRepository(Protocol):
    def departments(self) -> list[str]:
        """שמות כל המחלקות (גם מחלקה בלי קורסים)."""
        ...

    def courses_in(self, dept: str) -> list[dict] | None:
        """הקורסים של מחלקה: [{"id", "name", "prereqs", "price"}, ...].
        מחלקה שלא קיימת -> None. מחלקה ריקה -> []."""
        ...


class InMemoryCourseRepository:
    """המימוש הראשון: עוטף את ה-dict שהיה לנו מאז מעבדה 1."""

    def __init__(self, db: dict[str, list[dict]]):
        self._db = db

    def departments(self) -> list[str]:
        return list(self._db)

    def courses_in(self, dept: str) -> list[dict] | None:
        if dept not in self._db:
            return None
        # עותקים: מי שמקבל את הרשימה לא יכול לשנות בטעות את "בסיס הנתונים"
        return [{**course, "prereqs": list(course["prereqs"])} for course in self._db[dept]]


# ---------- סטודנטים ----------
class IStudentRepository(Protocol):
    def all(self) -> list[Student]: ...

    def get(self, student_id: str) -> Student | None: ...


class InMemoryStudentRepository:
    def __init__(self, rows: list[dict]):
        self._students = {row["id"]: Student(row["id"], row["name"], row["department"],
                                             is_excellent=row.get("is_excellent", False))
                          for row in rows}

    def all(self) -> list[Student]:
        return list(self._students.values())

    def get(self, student_id: str) -> Student | None:
        return self._students.get(student_id)
