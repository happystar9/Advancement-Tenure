def return_notes_sql(dossier_alias):
    return f"""COALESCE((
        SELECT json_agg(
            json_build_object(
                'note', rn.note,
                'sentAt', rn.created_at,
                'sentBy', NULLIF(TRIM(COALESCE(rn_staff.first_name, '') || ' ' || COALESCE(rn_staff.last_name, '')), '')
            )
            ORDER BY rn.created_at DESC, rn.id DESC
        )
        FROM dossier_return_note rn
        LEFT JOIN staff rn_staff ON rn_staff.id = rn.staff_id
        WHERE rn.dossier_id = {dossier_alias}.id
    ), '[]'::json)"""
