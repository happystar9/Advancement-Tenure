from app.db import query

SEMESTERS_SQL = """
SELECT academic_year, term, starts_on, ends_on
FROM academic_term
ORDER BY starts_on
"""

SAVE_TERM_SQL = """
INSERT INTO academic_term (academic_year, term, term_code, description, starts_on, ends_on)
VALUES ($1, $2, $3, $4, $5, $6)
ON CONFLICT (academic_year, term) DO UPDATE
SET term_code = EXCLUDED.term_code,
    description = EXCLUDED.description,
    starts_on = EXCLUDED.starts_on,
    ends_on = EXCLUDED.ends_on,
    synced_at = NOW()
"""


def _to_semester(row):
    return {
        "academic_year": row["academic_year"],
        "term": row["term"],
        "starts_on": row["starts_on"].isoformat(),
        "ends_on": row["ends_on"].isoformat(),
    }


async def load_academic_semesters(client=None):
    """Fall and spring semesters from the last Banner pull. academic_year is the fall year."""
    run_query = client.query if client else query
    result = await run_query(SEMESTERS_SQL)

    return [_to_semester(row) for row in result.rows]


async def save_academic_terms(client, terms):
    """Saves the pulled terms inside the caller's transaction."""
    for term in terms:
        await client.query(SAVE_TERM_SQL, [
            term["academic_year"],
            term["term"],
            term["term_code"],
            term["description"],
            term["starts_on"],
            term["ends_on"],
        ])

    return len(terms)
