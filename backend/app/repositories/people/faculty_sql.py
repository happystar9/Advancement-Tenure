from app.repositories.people.tenure_reduction_sql import tenure_reduction_sql
from app.repositories.table.mou_files_sql import mou_files_lateral_sql


FACULTY_SQL = f"""
  SELECT
    f.id,
    f.first_name,
    f.last_name,
    f.email,
    f.department,
    f.division,
    f.tenure_status,
    f.employee_class,
    f.rank,
    f.first_hire_date,
    {tenure_reduction_sql()},
    f.rank_started_on,
    f.has_terminal_degree,
    f.advancement_opt_in,
    f.advancement_opt_in_changed_at,
    f.badger_id,
    f.left_on,
    role.name AS role_name,
    latest.id AS review_id,
    latest_type.type AS review_type,
    latest.target_rank,
    latest.date_started,
    latest.date_due,
    latest.pres_approve,
    latest.provost_forward,
    latest.bot_approve,
    latest.fet_forward,
    latest.at_forward,
    latest.ended_early_at,
    latest.at_changed_at,
    latest.provost_changed_at,
    latest.pres_changed_at,
    latest.bot_changed_at,
    fet_lead.name AS fet_lead_name,
    fet_team.names AS fet_team_names,
    COALESCE(interim_review.has_review, FALSE) AS has_interim_review,
    dean.name AS dean_name,
    chair.name AS chair_name,
    office.office AS office_name,
    mou_files.files AS mou_files
  FROM faculty f
  JOIN role ON role.id = f.role_id
  LEFT JOIN LATERAL (
    SELECT fo.office
    FROM faculty_office fo
    WHERE fo.faculty_id = f.id
      AND fo.ended_on IS NULL
    LIMIT 1
  ) office ON TRUE
  LEFT JOIN LATERAL (
    SELECT
      rv.id,
      rv.type_id,
      rv.date_started,
      rv.date_due,
      rv.pres_approve,
      rv.provost_forward,
      rv.bot_approve,
      rv.fet_forward,
      rv.at_forward,
      rv.ended_early_at,
      rv.at_changed_at,
      rv.provost_changed_at,
      rv.pres_changed_at,
      rv.bot_changed_at,
      rv.target_rank
    FROM dossier d
    JOIN review rv ON rv.dossier_id = d.id
    WHERE d.faculty_id = f.id
    ORDER BY rv.date_started DESC
    LIMIT 1
  ) latest ON TRUE
  LEFT JOIN review_type latest_type ON latest_type.id = latest.type_id
  LEFT JOIN LATERAL (
    SELECT TRIM(lead.first_name || ' ' || lead.last_name) AS name
    FROM fac_review fr
    JOIN faculty lead ON lead.id = fr.fac_id
    WHERE fr.review_id = latest.id
      AND fr.role_id = (SELECT id FROM role WHERE name = 'fet_lead')
      AND fr.removed_at IS NULL
    LIMIT 1
  ) fet_lead ON TRUE
  LEFT JOIN LATERAL (
    SELECT STRING_AGG(TRIM(tm.first_name || ' ' || tm.last_name), ', ' ORDER BY tm.last_name, tm.first_name) AS names
    FROM fac_review fr
    JOIN faculty tm ON tm.id = fr.fac_id
    WHERE fr.review_id = latest.id
      AND fr.role_id = (SELECT id FROM role WHERE name = 'fet_member')
      AND fr.removed_at IS NULL
  ) fet_team ON TRUE
  LEFT JOIN LATERAL (
    SELECT TRIM(dn.first_name || ' ' || dn.last_name) AS name
    FROM faculty_office dean_office
    JOIN faculty dn ON dn.id = dean_office.faculty_id
    WHERE dean_office.office = 'division_dean'
      AND dean_office.ended_on IS NULL
      AND dean_office.division = f.division
    LIMIT 1
  ) dean ON TRUE
  LEFT JOIN LATERAL (
    SELECT TRIM(ch.first_name || ' ' || ch.last_name) AS name
    FROM faculty_office chair_office
    JOIN faculty ch ON ch.id = chair_office.faculty_id
    WHERE chair_office.office = 'department_chair'
      AND chair_office.ended_on IS NULL
      AND chair_office.department = f.department
    LIMIT 1
  ) chair ON TRUE
  LEFT JOIN LATERAL (
    SELECT TRUE AS has_review
    FROM dossier d
    JOIN review rv ON rv.dossier_id = d.id
    JOIN review_type rt ON rt.id = rv.type_id
    WHERE d.faculty_id = f.id
      AND rt.type IN ('interim', 'advancement_+_interim')
    LIMIT 1
  ) interim_review ON TRUE
  LEFT JOIN LATERAL (
    SELECT d.id, d.faculty_id, d.created_date
    FROM dossier d
    WHERE d.faculty_id = f.id
    ORDER BY d.created_date DESC, d.id DESC
    LIMIT 1
  ) current_dossier ON TRUE
  {mou_files_lateral_sql("current_dossier")}
"""
