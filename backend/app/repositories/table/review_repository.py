from typing import Any

from pydantic import BaseModel

from app.db import query
from app.lib.fet_forms.recommendation_letter import (
    LETTER_ALL_AGREED_SQL,
    LETTER_EXISTS_SQL,
)
from app.lib.fet_forms.step_due_extensions import (
    STEP_DUE_EXTENSIONS,
    step_due_extensions,
)
from app.lib.people.id_photo import id_photo_url
from app.repositories.dossiers.dossier_contents import (
    dossier_percent,
    filled_labels_sql,
)
from app.repositories.dossiers.return_notes_sql import return_notes_sql
from app.repositories.people.tenure_reduction_sql import tenure_reduction_sql
from app.repositories.table.mou_files_sql import mou_files_lateral_sql
from app.repositories.row_values import number_or_0


class Review(BaseModel):
    id: Any
    facultyId: Any
    firstName: Any
    lastName: Any
    email: Any = None
    photoUrl: Any = None
    department: Any
    division: Any
    rank: Any
    tenureStatus: Any
    reviewType: Any
    targetRank: Any = None
    dateStarted: Any
    dateDue: Any
    isPresApprove: Any
    presChangedAt: Any
    isProvostForward: Any
    provostChangedAt: Any
    isBotApprove: Any
    botChangedAt: Any = None
    atRecommend: Any = None
    isAtForward: Any
    atChangedAt: Any = None
    isFetForward: Any
    endedEarlyAt: Any = None
    endedEarlyReason: Any = None
    dossierSubmittedAt: Any = None
    aaStatus: Any = None
    aaReturnNote: Any = None
    aaReturnNotes: Any = None
    dueExtendedTo: Any = None
    dossierPercent: Any = 0
    dueExtensions: Any = None
    employmentStartDate: Any = None
    tenureReduction: Any = None
    fetLeadName: Any
    fetTeamNames: Any
    deanName: Any
    hasFetLetter: Any
    allFetMembersAgreed: Any
    letterSentAt: Any
    isLetterSentChair: Any = False
    isLetterSentDean: Any = False
    hasComprehensiveReview: Any
    hasMou: Any = False
    mouFiles: Any = None
    hasAnnualEvaluation: Any = False
    hasActionPlan: Any = False
    hasAtLetter: Any = False
    hasResponse: Any
    observationCount: Any
    unsignedCount: Any
    unreviewedDossierCount: Any = 0


def to_review(row):
    return Review(
        id=row["id"],
        facultyId=row["faculty_id"],
        firstName=row["first_name"],
        lastName=row["last_name"],
        email=row.get("email"),
        photoUrl=id_photo_url(row.get("badger_id")),
        department=row["department"],
        division=row["division"],
        rank=row["rank"],
        tenureStatus=row["tenure_status"],
        reviewType=row["review_type"],
        targetRank=row.get("target_rank"),
        dateStarted=row["date_started"],
        dateDue=row["date_due"],
        isPresApprove=row["pres_approve"],
        presChangedAt=row["pres_changed_at"],
        isProvostForward=row["provost_forward"],
        provostChangedAt=row["provost_changed_at"],
        isBotApprove=row["bot_approve"],
        botChangedAt=row.get("bot_changed_at"),
        atRecommend=row.get("at_recommend"),
        isAtForward=row["at_forward"],
        atChangedAt=row.get("at_changed_at"),
        isFetForward=row["fet_forward"],
        endedEarlyAt=row.get("ended_early_at"),
        endedEarlyReason=row.get("ended_early_reason"),
        dossierSubmittedAt=row.get("dossier_submitted_at"),
        aaStatus=row.get("aa_status"),
        aaReturnNote=row.get("aa_return_note"),
        aaReturnNotes=row.get("aa_return_notes") or [],
        dueExtendedTo=row.get("due_extended_to"),
        dossierPercent=dossier_percent(row.get("filled_dossier_labels")),
        dueExtensions=step_due_extensions(row),
        employmentStartDate=row.get("employment_start_date"),
        tenureReduction=row.get("tenure_reduction"),
        fetLeadName=row["fet_lead_name"],
        fetTeamNames=row["fet_team_names"],
        deanName=row["dean_name"],
        hasFetLetter=row["has_fet_letter"],
        allFetMembersAgreed=row["all_fet_members_agreed"],
        letterSentAt=row["lor_sent_at"],
        isLetterSentChair=bool(row.get("lor_sent_chair")),
        isLetterSentDean=bool(row.get("lor_sent_dean")),
        hasComprehensiveReview=row["has_comprehensive_review"],
        hasMou=row.get("has_mou"),
        mouFiles=row.get("mou_files") or [],
        hasAnnualEvaluation=row.get("has_annual_evaluation"),
        hasActionPlan=row.get("has_action_plan"),
        hasAtLetter=row.get("has_at_letter"),
        hasResponse=row["has_response"],
        observationCount=number_or_0(row["observation_count"]),
        unsignedCount=number_or_0(row["unsigned_count"]),
        unreviewedDossierCount=number_or_0(row.get("unreviewed_dossier_count")),
    ).model_dump()


async def find_all_reviews(type=None, types=None):
    params = []
    type_clause = ""
    wanted = [item for item in (types or []) if item] or ([type] if type else [])

    if len(wanted) == 1:
        params.append(wanted[0])
        type_clause = "WHERE rt.type = $1"
    elif len(wanted) > 1:
        params.extend(wanted)
        slots = ", ".join(f"${index}" for index in range(1, len(wanted) + 1))
        type_clause = f"WHERE rt.type IN ({slots})"

    result = await query(
        f"""{REVIEW_SQL}
     {type_clause}
     ORDER BY rv.date_due ASC, f.last_name, f.first_name""",
        params,
    )

    return [to_review(row) for row in result.rows]


REVIEW_SQL = f"""
  SELECT
    rv.id,
    f.id AS faculty_id,
    f.first_name,
    f.last_name,
    f.email,
    f.badger_id,
    f.department,
    f.division,
    f.rank,
    f.first_hire_date AS employment_start_date,
    {tenure_reduction_sql()},
    f.tenure_status,
    rt.type AS review_type,
    rv.target_rank,
    rv.date_started,
    rv.date_due,
    rv.letter_due_extended_to,
    rv.response_due_extended_to,
    rv.packet_due_extended_to,
    rv.pres_approve,
    rv.pres_changed_at,
    rv.provost_forward,
    rv.provost_changed_at,
    rv.bot_approve,
    rv.bot_changed_at,
    rv.at_recommend,
    rv.at_forward,
    rv.at_changed_at,
    rv.fet_forward,
    rv.ended_early_at,
    rv.ended_early_reason,
    d.submitted_at AS dossier_submitted_at,
    d.aa_status,
    d.aa_return_note,
    {return_notes_sql("d")} AS aa_return_notes,
    d.due_extended_to,
    {filled_labels_sql("d")} AS filled_dossier_labels,
    TRIM(lead.first_name || ' ' || lead.last_name) AS fet_lead_name,
    (
      SELECT STRING_AGG(TRIM(tm.first_name || ' ' || tm.last_name), ', ' ORDER BY tm.last_name, tm.first_name)
      FROM fac_review fr_team
      JOIN faculty tm ON tm.id = fr_team.fac_id
      WHERE fr_team.review_id = rv.id
        AND fr_team.role_id = (SELECT id FROM role WHERE name = 'fet_member')
        AND fr_team.removed_at IS NULL
    ) AS fet_team_names,
    (
      SELECT TRIM(dn.first_name || ' ' || dn.last_name)
      FROM faculty_office dean_office
      JOIN faculty dn ON dn.id = dean_office.faculty_id
      WHERE dean_office.office = 'division_dean'
        AND dean_office.ended_on IS NULL
        AND dean_office.division = f.division
      LIMIT 1
    ) AS dean_name,
    {LETTER_EXISTS_SQL} AS has_fet_letter,
    ({LETTER_ALL_AGREED_SQL}) AS all_fet_members_agreed,
    rv.lor_sent_at,
    rv.lor_sent_chair,
    rv.lor_sent_dean,
    EXISTS (
      SELECT 1
      FROM doc_review dr
      JOIN response resp ON resp.id = dr.response_id
      WHERE dr.review_id = rv.id
        AND resp.is_submitted = TRUE
        AND resp.superseded_at IS NULL
    ) AS has_response,
    mou_files.files AS mou_files,
    json_array_length(mou_files.files) > 0 AS has_mou,
    EXISTS (
      SELECT 1
      FROM dossier_doc dd_annual
      JOIN doc annual ON annual.id = dd_annual.doc_id
      JOIN dossier_category annual_category ON annual_category.id = annual.category_id
      WHERE dd_annual.dossier_id = d.id
        AND annual_category.label IN ('Annual Evaluations', 'Annual Reviews', 'Annual evaluations')
        AND annual.is_sample = FALSE
    ) AS has_annual_evaluation,
    EXISTS (
      SELECT 1
      FROM dossier_doc dd_plan
      JOIN doc plan_doc ON plan_doc.id = dd_plan.doc_id
      JOIN dossier_category plan_category ON plan_category.id = plan_doc.category_id
      WHERE dd_plan.dossier_id = d.id
        AND plan_category.label = 'Action Plan for Faculty (Form E)'
        AND plan_doc.is_sample = FALSE
        AND plan_doc.created_at > NOW() - INTERVAL '365 days'
    ) AS has_action_plan,
    (
      rv.at_synopsis IS NOT NULL
      OR EXISTS (
        SELECT 1
        FROM doc_review at_dr
        JOIN doc at_doc ON at_doc.id = at_dr.doc_id
        JOIN dossier_category at_category ON at_category.id = at_doc.category_id
        WHERE at_dr.review_id = rv.id
          AND at_category.label = 'A&T interview synopsis'
      )
    ) AS has_at_letter,
    EXISTS (
      SELECT 1
      FROM comprehensive_review cr
      WHERE cr.review_id = rv.id
        AND cr.kind = 'group'
    ) AS has_comprehensive_review,
    (
      SELECT COUNT(*)
      FROM course_observation co
      JOIN fac_review fr ON fr.id = co.fac_review_id
      WHERE fr.review_id = rv.id
        AND co.status = 'submitted'
    ) AS observation_count,
    (
      SELECT COUNT(*)
      FROM fac_review fr_sign
      JOIN role sign_role ON sign_role.id = fr_sign.role_id
      WHERE fr_sign.review_id = rv.id
        AND sign_role.name IN ('fet_lead', 'fet_member')
        AND fr_sign.removed_at IS NULL
        AND fr_sign.lor_approval_status IS NULL
    ) AS unsigned_count,
    (
      SELECT COUNT(*)
      FROM fac_review fr_dossier
      JOIN role dossier_role ON dossier_role.id = fr_dossier.role_id
      WHERE fr_dossier.review_id = rv.id
        AND dossier_role.name IN ('fet_lead', 'fet_member')
        AND fr_dossier.removed_at IS NULL
        AND fr_dossier.dossier_reviewed_at IS NULL
    ) AS unreviewed_dossier_count
  FROM review rv
  JOIN review_type rt ON rt.id = rv.type_id
  LEFT JOIN dossier d ON d.id = rv.dossier_id
  {mou_files_lateral_sql("d")}
  LEFT JOIN faculty f ON f.id = d.faculty_id
  LEFT JOIN fac_review fr_lead
    ON fr_lead.review_id = rv.id
   AND fr_lead.role_id = (SELECT id FROM role WHERE name = 'fet_lead')
   AND fr_lead.removed_at IS NULL
  LEFT JOIN faculty lead ON lead.id = fr_lead.fac_id
"""


EXTENSION_COLUMNS = {step["column"] for step in STEP_DUE_EXTENSIONS.values()}


async def set_step_due_extension(review_id, column, extension):
    if column not in EXTENSION_COLUMNS:
        raise ValueError(f"Unknown due date column: {column}")

    result = await query(
        f"""UPDATE review
           SET {column} = $2::date
           WHERE id = $1
           RETURNING id""",
        [review_id, extension],
    )

    return bool(result.rows)
