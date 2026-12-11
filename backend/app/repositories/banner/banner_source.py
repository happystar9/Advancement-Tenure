import asyncio
import logging
import os
from pathlib import Path

import oracledb

from app.errors import HttpError
from app.lib.banner.jdbc_url import dsn_from_jdbc_url

logger = logging.getLogger("app")

BANNER_NOT_SET_UP = "Banner connection is not set up"
BANNER_UNREACHABLE = "Could not read from Banner. Try again later"

ORACLE_CONFIG_DIR = Path(__file__).resolve().parents[3] / "oracle"

_client_state = {"is_ready": False}


def _connection_settings():
    username = os.environ.get("ORACLE_USERNAME")
    password = os.environ.get("ORACLE_PASSWORD")
    jdbc_url = os.environ.get("ORACLE_JDBC_URL")

    if not username or not password or not jdbc_url:
        logger.error("Banner connection is not set up. Add the ORACLE_ values to .env.")

        raise HttpError(503, BANNER_NOT_SET_UP)

    try:
        dsn = dsn_from_jdbc_url(jdbc_url)
    except ValueError as error:
        logger.error("Banner connection is not set up: %s", error)

        raise HttpError(503, BANNER_NOT_SET_UP) from error

    return {"user": username, "password": password, "dsn": dsn}


def is_banner_configured():
    return all(os.environ.get(name) for name in ("ORACLE_USERNAME", "ORACLE_PASSWORD", "ORACLE_JDBC_URL"))


def _start_thick_client():
    """Native network encryption (AES256, SHA512) needs thick mode. The Dockerfile puts
    the Instant Client on the library path; sqlnet.ora in backend/oracle holds the settings.
    """
    if _client_state["is_ready"]:
        return

    oracledb.init_oracle_client(config_dir=str(ORACLE_CONFIG_DIR))
    _client_state["is_ready"] = True


def _read_banner(sql, params=None):
    settings = _connection_settings()

    try:
        _start_thick_client()

        with oracledb.connect(**settings) as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql, params or {})
                names = [column[0] for column in cursor.description or []]

                return [dict(zip(names, row)) for row in cursor.fetchall()]
    except oracledb.Error as error:
        logger.exception("Could not read from Banner")

        raise HttpError(502, BANNER_UNREACHABLE) from error


async def fetch_banner_faculty():
    return await asyncio.to_thread(_read_banner, BANNER_FACULTY_SQL)


async def fetch_banner_courses():
    return await asyncio.to_thread(_read_banner, BANNER_COURSES_SQL)


async def fetch_banner_terms():
    return await asyncio.to_thread(_read_banner, BANNER_TERMS_SQL)


# Active faculty from Banner: a current faculty record (SIBINST, status AC) and an
# active or on-leave HR record (PEBEMPL A or L). Faculty with no tenure status or an
# Ineligible one are left out unless they are a chair or dean.
# has_taught_recently is Y when they hold a section that started in the last year.
# employee_class is Banner's employee class; the "Adjunct Employees" and
# "Out of State Adjunct Employees" classes are left out. Department chairs and deans are
# flagged from current job titles; "Assoc Dean", "Dean of Students" and
# "Dean Responsibilities" do not count. Anyone holding a current "Early Retirees",
# "Provost" or "President" job title is left out; "Vice President" and "Associate
# Provost" are not matched. primary_job_title is the title of their
# current primary job (contract type P), shown to admins when Banner has no rank.
# first_hire_date is the start date: PEBEMPL current hire date, since rehired
# faculty keep an old first hire date from earlier employment.
BANNER_FACULTY_SQL = r"""
WITH current_term AS (
    SELECT MAX(stvterm_code) AS term_code
    FROM saturn.stvterm
    WHERE stvterm_start_date <= SYSDATE
),
latest_faculty AS (
    SELECT s.sibinst_pidm AS pidm,
           s.sibinst_fcst_code,
           ROW_NUMBER() OVER (PARTITION BY s.sibinst_pidm
                              ORDER BY s.sibinst_term_code_eff DESC) AS rn
    FROM saturn.sibinst s
    WHERE s.sibinst_term_code_eff <= (SELECT term_code FROM current_term)
),
college_email AS (
    SELECT goremal_pidm AS pidm,
           goremal_email_address,
           ROW_NUMBER() OVER (PARTITION BY goremal_pidm
                              ORDER BY CASE WHEN goremal_preferred_ind = 'Y' THEN 0 ELSE 1 END,
                                       goremal_activity_date DESC) AS rn
    FROM general.goremal
    WHERE goremal_emal_code = 'ID'
      AND goremal_status_ind = 'A'
),
current_rank AS (
    SELECT r.perrank_pidm AS pidm,
           r.perrank_rank_code,
           ROW_NUMBER() OVER (PARTITION BY r.perrank_pidm
                              ORDER BY r.perrank_begin_date DESC,
                                       r.perrank_action_date DESC) AS rn
    FROM payroll.perrank r
    WHERE r.perrank_begin_date <= SYSDATE
),
rank_since AS (
    SELECT r.perrank_pidm AS pidm,
           MIN(r.perrank_begin_date) AS rank_start_date
    FROM payroll.perrank r
    JOIN current_rank cr
      ON cr.pidm = r.perrank_pidm
     AND cr.rn = 1
     AND cr.perrank_rank_code = r.perrank_rank_code
    GROUP BY r.perrank_pidm
),
current_appt AS (
    SELECT a.perappt_pidm AS pidm,
           a.perappt_tenure_code,
           a.perappt_tenure_eff_date,
           ROW_NUMBER() OVER (PARTITION BY a.perappt_pidm
                              ORDER BY a.perappt_appt_eff_date DESC,
                                       a.perappt_action_date DESC) AS rn
    FROM payroll.perappt a
    WHERE a.perappt_appt_eff_date <= SYSDATE
),
home_dept AS (
    SELECT d.sirdpcl_pidm AS pidm,
           d.sirdpcl_dept_code,
           ROW_NUMBER() OVER (PARTITION BY d.sirdpcl_pidm
                              ORDER BY d.sirdpcl_term_code_eff DESC,
                                       CASE WHEN d.sirdpcl_home_ind = 'Y' THEN 0 ELSE 1 END,
                                       d.sirdpcl_percentage DESC) AS rn
    FROM saturn.sirdpcl d
    WHERE d.sirdpcl_term_code_eff <= (SELECT term_code FROM current_term)
),
recent_teaching AS (
    SELECT DISTINCT c.pidm
    FROM faculty_section_assignment_v1 c
    WHERE c.start_date >= ADD_MONTHS(TRUNC(SYSDATE), -12)
      AND c.start_date <= SYSDATE
),
current_offices AS (
    SELECT b.nbrbjob_pidm AS pidm,
           MAX(CASE WHEN REGEXP_LIKE(j.nbrjobs_desc, '(^|,)\s*(Dept\s+)?(Co-)?Chair\s*(,|$)', 'i')
                    THEN 'Y' END) AS is_chair,
           MAX(CASE WHEN REGEXP_LIKE(j.nbrjobs_desc, '(^|,)\s*Dean\s*(,|$)', 'i')
                    THEN 'Y' END) AS is_dean,
           MAX(CASE WHEN REGEXP_LIKE(j.nbrjobs_desc,
                                     '(^|,)\s*(Early\s+Retirees?|Provost|President)\s*(,|$)', 'i')
                    THEN 'Y' END) AS has_excluded_title
    FROM posnctl.nbrbjob b
    JOIN posnctl.nbrjobs j
      ON j.nbrjobs_pidm = b.nbrbjob_pidm
     AND j.nbrjobs_posn = b.nbrbjob_posn
     AND j.nbrjobs_suff = b.nbrbjob_suff
     AND j.nbrjobs_effective_date = (
         SELECT MAX(j2.nbrjobs_effective_date)
         FROM posnctl.nbrjobs j2
         WHERE j2.nbrjobs_pidm = j.nbrjobs_pidm
           AND j2.nbrjobs_posn = j.nbrjobs_posn
           AND j2.nbrjobs_suff = j.nbrjobs_suff
           AND j2.nbrjobs_effective_date <= SYSDATE
     )
    WHERE (b.nbrbjob_end_date IS NULL OR b.nbrbjob_end_date >= SYSDATE)
      AND j.nbrjobs_status = 'A'
    GROUP BY b.nbrbjob_pidm
),
primary_job AS (
    SELECT b.nbrbjob_pidm AS pidm,
           j.nbrjobs_desc,
           ROW_NUMBER() OVER (PARTITION BY b.nbrbjob_pidm
                              ORDER BY b.nbrbjob_begin_date DESC) AS rn
    FROM posnctl.nbrbjob b
    JOIN posnctl.nbrjobs j
      ON j.nbrjobs_pidm = b.nbrbjob_pidm
     AND j.nbrjobs_posn = b.nbrbjob_posn
     AND j.nbrjobs_suff = b.nbrbjob_suff
     AND j.nbrjobs_effective_date = (
         SELECT MAX(j2.nbrjobs_effective_date)
         FROM posnctl.nbrjobs j2
         WHERE j2.nbrjobs_pidm = j.nbrjobs_pidm
           AND j2.nbrjobs_posn = j.nbrjobs_posn
           AND j2.nbrjobs_suff = j.nbrjobs_suff
           AND j2.nbrjobs_effective_date <= SYSDATE
     )
    WHERE b.nbrbjob_contract_type = 'P'
      AND (b.nbrbjob_end_date IS NULL OR b.nbrbjob_end_date >= SYSDATE)
      AND j.nbrjobs_status = 'A'
)
SELECT sp.spriden_id                AS banner_id,
       sp.spriden_first_name        AS first_name,
       sp.spriden_last_name         AS last_name,
       em.goremal_email_address     AS college_email,
       pe.pebempl_current_hire_date AS first_hire_date,
       rk.ptrrank_desc              AS rank,
       rs.rank_start_date,
       tn.ptrtenr_desc              AS tenure_status,
       ap.perappt_tenure_eff_date   AS tenure_date,
       hd.sirdpcl_dept_code         AS department_code,
       dp.stvdept_desc              AS department,
       NVL(jo.is_chair, 'N')        AS is_chair,
       NVL(jo.is_dean, 'N')         AS is_dean,
       ec.ptrecls_long_desc         AS employee_class,
       pj.nbrjobs_desc              AS primary_job_title,
       CASE WHEN rt.pidm IS NULL THEN 'N' ELSE 'Y' END AS has_taught_recently
FROM latest_faculty f
JOIN saturn.spriden sp
  ON sp.spriden_pidm = f.pidm
 AND sp.spriden_change_ind IS NULL
JOIN payroll.pebempl pe        ON pe.pebempl_pidm = f.pidm
LEFT JOIN payroll.ptrecls ec   ON ec.ptrecls_code = pe.pebempl_ecls_code
LEFT JOIN college_email em     ON em.pidm = f.pidm AND em.rn = 1
LEFT JOIN current_rank cr      ON cr.pidm = f.pidm AND cr.rn = 1
LEFT JOIN payroll.ptrrank rk   ON rk.ptrrank_code = cr.perrank_rank_code
LEFT JOIN rank_since rs        ON rs.pidm = f.pidm
LEFT JOIN current_appt ap      ON ap.pidm = f.pidm AND ap.rn = 1
LEFT JOIN payroll.ptrtenr tn   ON tn.ptrtenr_code = ap.perappt_tenure_code
LEFT JOIN home_dept hd         ON hd.pidm = f.pidm AND hd.rn = 1
LEFT JOIN saturn.stvdept dp    ON dp.stvdept_code = hd.sirdpcl_dept_code
LEFT JOIN current_offices jo   ON jo.pidm = f.pidm
LEFT JOIN recent_teaching rt   ON rt.pidm = f.pidm
LEFT JOIN primary_job pj       ON pj.pidm = f.pidm AND pj.rn = 1
WHERE f.rn = 1
  AND f.sibinst_fcst_code = 'AC'
  AND pe.pebempl_empl_status IN ('A', 'L')
  AND NVL(jo.has_excluded_title, 'N') = 'N'
  AND NVL(REPLACE(LOWER(TRIM(ec.ptrecls_long_desc)), '-', ' '), ' ')
      NOT IN ('adjunct employees', 'out of state adjunct employees')
  AND (
      NVL(LOWER(TRIM(tn.ptrtenr_desc)), 'ineligible') <> 'ineligible'
      OR jo.is_chair = 'Y'
      OR jo.is_dean = 'Y'
  )
"""


# Every section assignment whose section started in the last three years, for
# everyone, read once per Banner pull. Sections that have not started yet are kept;
# the courses view hides them until their start date. The view is keyed by PIDM, so
# the Banner ID we store is mapped through the current SPRIDEN row.
BANNER_COURSES_SQL = r"""
SELECT sp.spriden_id AS banner_id,
       c.term_code,
       c.term_description,
       c.crn,
       c.start_date,
       c.subject_code,
       c.course_number,
       c.section_number,
       c.course_title,
       c.schedule_type,
       c.section_status,
       c.enrollment,
       c.max_enrollment,
       c.is_primary_instructor
FROM faculty_section_assignment_v1 c
JOIN saturn.spriden sp
  ON sp.spriden_pidm = c.pidm
 AND sp.spriden_change_ind IS NULL
WHERE c.start_date >= ADD_MONTHS(TRUNC(SYSDATE), -36)
"""


# Fall and spring semesters from the Banner term table. Only plain "Fall 2026" and
# "Spring 2027" descriptions are kept, which leaves out summer and any special
# terms. Terms before 2000 are skipped because they used the old quarter system.
BANNER_TERMS_SQL = r"""
SELECT t.stvterm_code       AS term_code,
       t.stvterm_desc       AS term_description,
       t.stvterm_start_date AS start_date,
       t.stvterm_end_date   AS end_date
FROM saturn.stvterm t
WHERE REGEXP_LIKE(TRIM(t.stvterm_desc), '^(Fall|Spring) [0-9]{4}$')
  AND t.stvterm_start_date >= DATE '2000-01-01'
  AND t.stvterm_end_date IS NOT NULL
ORDER BY t.stvterm_start_date
"""
