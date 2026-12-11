from app.db import query
from app.lib.dossiers.dossier_submit import required_dossier_percent
from app.repositories.dossiers.dossier_rows import DossierCategory, DossierFolder, to_doc


def display_category_label(label):
    return {
        "MOU/LOA": "MOUs/LOAs",
        "Annual evaluations": "Annual Evaluations",
        "Annual Reviews": "Annual Evaluations",
    }.get(label, label)


def filled_labels_sql(dossier_alias):
    return f"""ARRAY(
      SELECT DISTINCT dossier_category.label
      FROM dossier_category
      JOIN doc ON doc.category_id = dossier_category.id
      JOIN dossier_doc ON dossier_doc.doc_id = doc.id
      WHERE dossier_doc.dossier_id = {dossier_alias}.id
        AND doc.is_sample = FALSE
    )"""


def dossier_percent(filled_labels):
    return required_dossier_percent([display_category_label(label) for label in filled_labels or []])


async def find_dossier_docs(dossier_id):
    result = await query(
        """SELECT
        doc.id,
        doc.name,
        doc.is_submitted,
        doc.is_locked,
        doc.is_sample,
        doc.created_at,
        doc.file_modified_at,
        doc_type.type AS doc_type,
        doc.category_id,
        doc.folder_id,
        doc.is_from_academic_affairs,
        faculty.first_name,
        faculty.last_name,
        annual_review.review_type,
        annual_review.review_started
     FROM dossier_doc
     JOIN doc ON doc.id = dossier_doc.doc_id
     JOIN doc_type ON doc_type.id = doc.doctype_id
     JOIN faculty ON faculty.id = doc.created_by_faculty_id
     LEFT JOIN LATERAL (
        SELECT review_type.type AS review_type, review.date_started AS review_started
        FROM comprehensive_review
        JOIN review ON review.id = comprehensive_review.review_id
        JOIN review_type ON review_type.id = review.type_id
        WHERE comprehensive_review.doc_id = doc.id
        ORDER BY comprehensive_review.id DESC
        LIMIT 1
     ) annual_review ON TRUE
     WHERE dossier_doc.dossier_id = $1
     ORDER BY doc.created_at DESC""",
        [dossier_id],
    )

    return [to_doc(row) for row in result.rows]


async def find_filled_category_labels(dossier_id):
    result = await query(
        """SELECT DISTINCT dossier_category.label
     FROM dossier_category
     JOIN doc ON doc.category_id = dossier_category.id
     JOIN dossier_doc ON dossier_doc.doc_id = doc.id
     WHERE dossier_doc.dossier_id = $1
       AND doc.is_sample = FALSE""",
        [dossier_id],
    )

    return [display_category_label(row["label"]) for row in result.rows]


async def find_dossier_categories():
    result = await query(
        """SELECT id, label
     FROM dossier_category
     ORDER BY sort_order, id"""
    )

    return [
        DossierCategory(id=row["id"], label=display_category_label(row["label"])).model_dump()
        for row in result.rows
    ]

async def find_dossier_folders(dossier_id):
    result = await query(
        """SELECT id, category_id, parent_id, name
     FROM dossier_folder
     WHERE dossier_id = $1
     ORDER BY name, id""",
        [dossier_id],
    )

    return [
        DossierFolder(
            id=row["id"],
            categoryId=row["category_id"],
            parentId=row["parent_id"],
            name=row["name"],
        ).model_dump()
        for row in result.rows
    ]


async def find_folder_for_faculty(folder_id, faculty_id):
    result = await query(
        """SELECT
        dossier_folder.id,
        dossier_folder.dossier_id,
        dossier_folder.category_id,
        dossier_folder.parent_id,
        dossier_folder.name
     FROM dossier_folder
     JOIN dossier ON dossier.id = dossier_folder.dossier_id
     WHERE dossier_folder.id = $1
       AND dossier.faculty_id = $2""",
        [folder_id, faculty_id],
    )

    return result.rows[0] if result.rows else None
