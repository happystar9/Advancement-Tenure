"""Small builders for integration tests. Each writes only the rows a test needs."""

from dataclasses import dataclass
from itertools import count

from app.db import query
from app.errors import HttpError
from app.lib.auth.identity import identity_from_claims
from app.request_view import RequestView, UploadFileData

DEPARTMENT = "Biology"
DIVISION = "Science"
_next_number = count(1)


async def make_faculty(first_name, last_name, *, department=DEPARTMENT, division=DIVISION,
                       tenure_status="Tenured", rank="Associate Professor"):
    number = next(_next_number)
    email = f"{first_name}.{last_name}.{number}@test.example".lower()
    result = await query(
        """INSERT INTO faculty (banner_id, first_name, last_name, email, department, division,
                                tenure_status, rank, role_id, first_hire_date, rank_started_on)
           VALUES ($1, $2, $3, $4, $5, $6, $7, $8,
                   (SELECT id FROM role WHERE name = 'faculty_member'),
                   DATE '2020-08-15', DATE '2020-08-15')
           RETURNING id""",
        [f"T{number:08d}", first_name, last_name, email, department, division, tenure_status, rank],
    )

    return result.rows[0]["id"]


async def make_office(faculty_id, office, *, department=None, division=None):
    await query(
        """INSERT INTO faculty_office (faculty_id, office, department, division, started_on)
           VALUES ($1, $2, $3, $4, DATE '2024-07-01')""",
        [faculty_id, office, department, division],
    )


async def make_staff(first_name, last_name, role_name):
    number = next(_next_number)
    email = f"{first_name}.{last_name}.{number}@staff.test.example".lower()
    result = await query(
        """INSERT INTO staff (first_name, last_name, email, role_id)
           VALUES ($1, $2, $3, (SELECT id FROM role WHERE name = $4))
           RETURNING id""",
        [first_name, last_name, email, role_name],
    )
    staff_id = result.rows[0]["id"]
    await query(
        "INSERT INTO staff_role (staff_id, role_id) VALUES ($1, (SELECT id FROM role WHERE name = $2))",
        [staff_id, role_name],
    )

    return staff_id


async def email_of(table, person_id):
    result = await query(f"SELECT email FROM {table} WHERE id = $1", [person_id])

    return result.rows[0]["email"]


async def sign_in_faculty(faculty_id, role, **active):
    return await _sign_in(await email_of("faculty", faculty_id), role, active)


async def sign_in_staff(staff_id, role, **active):
    return await _sign_in(await email_of("staff", staff_id), role, active)


async def _sign_in(email, role, active):
    """The identity the OIDC middleware would build for this person, acting in `role`."""
    identity = await identity_from_claims({"email": email})
    identity["activeRole"] = role

    for key in ("activeFacultyId", "activeStaffId", "activeReviewId", "activeDossierId"):
        identity[key] = active.get(key)

    return identity


def request(identity, params=None, body=None, query_args=None, file=None):
    return RequestView(query=query_args, body=body, params=params, file=file, identity=identity)


def pdf_upload(name="letter.pdf", content=b"%PDF-1.4 test"):
    return UploadFileData(content, name, "application/pdf", len(content))


async def call(handler, req, *args):
    """Runs a handler the way the routes do: a raised HttpError becomes its error response."""
    try:
        return await handler(req, *args)
    except HttpError as error:
        return {"status": error.status_code, "json": {"error": str(error)}}


@dataclass
class Cast:
    candidate: int
    chair: int
    dean: int
    lead: int
    member_a: int
    member_b: int
    outsider: int
    admin: int
    atc: int
    provost: int
    president: int
    trustee: int


async def make_cast():
    """A tenure-track candidate in Biology / Science, their chair and dean, three tenured
    colleagues for the FET, an unrelated faculty member, and one staff member per staff role."""
    candidate = await make_faculty("Casey", "Candidate", tenure_status="On Track", rank="Assistant Professor")
    chair = await make_faculty("Charlie", "Chair")
    dean = await make_faculty("Dana", "Dean")
    await make_office(chair, "department_chair", department=DEPARTMENT, division=DIVISION)
    await make_office(dean, "division_dean", division=DIVISION)

    return Cast(
        candidate=candidate,
        chair=chair,
        dean=dean,
        lead=await make_faculty("Lee", "Lead"),
        member_a=await make_faculty("Avery", "Member"),
        member_b=await make_faculty("Blake", "Member"),
        outsider=await make_faculty("Olive", "Outsider", department="History", division="Humanities"),
        admin=await make_staff("Ada", "Admin", "admin"),
        atc=await make_staff("Atlas", "Committee", "atc"),
        provost=await make_staff("Paige", "Provost", "provost"),
        president=await make_staff("Pres", "Ident", "president"),
        trustee=await make_staff("Tru", "Stee", "board_of_trustees"),
    )


async def create_fet_team(cast, review_type="tenure", due_date="2027-03-01"):
    """Creates the candidate's review and FET through the admin handler; returns the review id."""
    from app.handlers.fet_teams.fet_team_handlers import handle_post_fet_team

    admin = await sign_in_staff(cast.admin, "admin")
    body = {
        "facultyId": cast.candidate,
        "leadId": cast.lead,
        "memberIds": [cast.lead, cast.member_a, cast.member_b],
        "dueDate": due_date,
        "reviewType": review_type,
    }
    result = await call(handle_post_fet_team, request(admin, body=body))
    assert result["status"] == 201, result

    review_id = result["json"]["team"]["reviewId"]
    await approve_dossier(review_id)

    return review_id


async def approve_dossier(review_id):
    """Marks the review's dossier approved by Academic Affairs, so the FET can start work."""
    await query(
        "UPDATE dossier SET aa_status = 'approved' WHERE id = (SELECT dossier_id FROM review WHERE id = $1)",
        [review_id],
    )
