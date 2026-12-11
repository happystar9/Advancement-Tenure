from app.db import query
from app.lib.banner.banner_course import to_course

COLUMNS = (
    ("banner_id", "text"),
    ("term_code", "text"),
    ("crn", "text"),
    ("term_description", "text"),
    ("start_date", "date"),
    ("subject_code", "text"),
    ("course_number", "text"),
    ("section_number", "text"),
    ("course_title", "text"),
    ("schedule_type", "text"),
    ("section_status", "text"),
    ("enrollment", "int"),
    ("max_enrollment", "int"),
    ("is_primary_instructor", "boolean"),
)

CLEAR_SQL = "DELETE FROM banner_course"

INSERT_SQL = f"""
INSERT INTO banner_course ({', '.join(name for name, _ in COLUMNS)})
SELECT * FROM UNNEST({', '.join(f'${index}::{kind}[]' for index, (_, kind) in enumerate(COLUMNS, start=1))})
"""

# Sections that started in the last three years, up to today, and on or after $2 when it is given.
FACULTY_COURSES_SQL = """
SELECT c.*
FROM banner_course c
JOIN faculty f ON f.banner_id = c.banner_id
WHERE f.id = $1
  AND c.start_date >= CURRENT_DATE - INTERVAL '36 months'
  AND c.start_date <= CURRENT_DATE
  AND ($2::date IS NULL OR c.start_date >= $2::date)
ORDER BY c.start_date DESC,
         c.term_code DESC,
         c.subject_code,
         c.course_number,
         c.section_number
"""


async def replace_banner_courses(client, courses):
    """Banner owns courses, so a pull replaces every stored section, inside the caller's transaction."""
    await client.query(CLEAR_SQL)

    if courses:
        await client.query(INSERT_SQL, [[course[name] for course in courses] for name, _ in COLUMNS])

    return len(courses)


async def find_faculty_courses(faculty_id, since=None):
    result = await query(FACULTY_COURSES_SQL, [faculty_id, since])

    return [to_course(row) for row in result.rows]
