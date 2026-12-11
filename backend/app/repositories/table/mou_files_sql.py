MOU_LABEL = "MOUs/LOAs"


def _mou_docs_in(dossier_id_sql):
    return f"""SELECT mou.id, mou.name, mou.created_at
        FROM dossier_doc dd_mou
        JOIN doc mou ON mou.id = dd_mou.doc_id
        JOIN dossier_category mou_category ON mou_category.id = mou.category_id
        WHERE dd_mou.dossier_id = {dossier_id_sql}
          AND mou_category.label = '{MOU_LABEL}'
          AND mou.is_sample = FALSE"""


def _previous_submitted_dossier_id(dossier_alias):
    return f"""(
        SELECT prev_dossier.id
        FROM dossier prev_dossier
        WHERE prev_dossier.faculty_id = {dossier_alias}.faculty_id
          AND prev_dossier.submitted_at IS NOT NULL
          AND (prev_dossier.created_date, prev_dossier.id) < ({dossier_alias}.created_date, {dossier_alias}.id)
        ORDER BY prev_dossier.created_date DESC, prev_dossier.id DESC
        LIMIT 1
    )"""


# A person's MOUs/LOAs come from their current dossier. Until the carry-over
# copies them in, the last submitted dossier before it stands in, so the
# table shows what the new dossier will hold.
def mou_files_lateral_sql(dossier_alias):
    return f"""LEFT JOIN LATERAL (
    SELECT COALESCE(
        json_agg(
            json_build_object('id', mou_file.id, 'name', mou_file.name, 'uploadedAt', mou_file.created_at)
            ORDER BY mou_file.created_at DESC, mou_file.id DESC
        ),
        '[]'::json
    ) AS files
    FROM (
        {_mou_docs_in(f"{dossier_alias}.id")}
        UNION ALL
        {_mou_docs_in(_previous_submitted_dossier_id(dossier_alias))}
          AND NOT EXISTS ({_mou_docs_in(f"{dossier_alias}.id")})
    ) mou_file
  ) mou_files ON TRUE"""
