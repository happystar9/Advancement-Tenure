from app.db import query
from app.lib.fet_forms.recommendation_letter import DISSENT_CATEGORY, LETTER_CATEGORY
from app.repositories.fet_forms.review_synopsis_repository import SYNOPSIS_CATEGORY

DOC_REVIEW_LINKS_SQL = """
SELECT co.doc_id, 'observation' AS kind, co.status = 'submitted' AS is_submitted,
       rv.lor_sent_candidate, rv.lor_sent_chair, rv.lor_sent_dean, rv.lor_sent_at,
       NULL::int AS author_id, FALSE AS is_superseded, rv.at_forward, rv.id AS review_id
  FROM course_observation co
  JOIN fac_review fr ON fr.id = co.fac_review_id
  JOIN review rv ON rv.id = fr.review_id
 WHERE co.doc_id = ANY($1::int[])
UNION ALL
SELECT ev.doc_id, 'observation_evidence', co.status = 'submitted',
       rv.lor_sent_candidate, rv.lor_sent_chair, rv.lor_sent_dean, rv.lor_sent_at, NULL, FALSE,
       rv.at_forward, rv.id
  FROM course_observation_evidence ev
  JOIN course_observation co ON co.id = ev.course_observation_id
  JOIN fac_review fr ON fr.id = co.fac_review_id
  JOIN review rv ON rv.id = fr.review_id
 WHERE ev.doc_id = ANY($1::int[])
UNION ALL
SELECT cr.doc_id, 'comprehensive_' || cr.kind, cr.status = 'submitted',
       rv.lor_sent_candidate, rv.lor_sent_chair, rv.lor_sent_dean, rv.lor_sent_at, NULL, FALSE,
       rv.at_forward, rv.id
  FROM comprehensive_review cr
  JOIN review rv ON rv.id = cr.review_id
 WHERE cr.doc_id = ANY($1::int[])
UNION ALL
SELECT dr.doc_id,
       CASE
         WHEN dr.response_id IS NOT NULL THEN 'response'
         WHEN dc.label = $2 THEN 'letter'
         WHEN dc.label = $3 THEN 'dissent'
         WHEN dc.label = $4 THEN 'synopsis'
         ELSE 'review_doc'
       END,
       COALESCE(resp.is_submitted, FALSE),
       rv.lor_sent_candidate, rv.lor_sent_chair, rv.lor_sent_dean, rv.lor_sent_at,
       COALESCE(resp.created_by_faculty_id, doc.created_by_faculty_id),
       resp.superseded_at IS NOT NULL, rv.at_forward, rv.id
  FROM doc_review dr
  JOIN doc ON doc.id = dr.doc_id
  JOIN dossier_category dc ON dc.id = doc.category_id
  JOIN review rv ON rv.id = dr.review_id
  LEFT JOIN response resp ON resp.id = dr.response_id
 WHERE dr.doc_id = ANY($1::int[])
"""


async def find_doc_review_links(doc_ids):
    """Every review record each doc belongs to, keyed by doc id. Docs tied to no review are left out."""
    ids = [int(doc_id) for doc_id in doc_ids if doc_id is not None]

    if not ids:
        return {}

    result = await query(DOC_REVIEW_LINKS_SQL, [ids, LETTER_CATEGORY, DISSENT_CATEGORY, SYNOPSIS_CATEGORY])
    links = {}

    for row in result.rows:
        links.setdefault(row["doc_id"], []).append(dict(row))

    return links
