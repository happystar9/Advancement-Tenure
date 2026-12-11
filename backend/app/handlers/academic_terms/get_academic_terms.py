from app.repositories.academic_terms import load_academic_semesters


def _to_dto(semester):
    return {
        "academicYear": semester["academic_year"],
        "term": semester["term"],
        "startsOn": semester["starts_on"],
        "endsOn": semester["ends_on"],
    }


async def handle_get_academic_terms(req):
    semesters = await load_academic_semesters()

    return {"status": 200, "json": {"terms": [_to_dto(item) for item in semesters]}}
