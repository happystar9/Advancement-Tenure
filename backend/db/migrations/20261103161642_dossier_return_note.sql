-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- Every note Academic Affairs sent when returning a dossier to its faculty member.
-- dossier.aa_return_note still holds the latest note for builds that read it; drop
-- it in a later release once nothing reads it.
CREATE TABLE dossier_return_note (
    id         SERIAL       PRIMARY KEY,
    dossier_id INT          NOT NULL REFERENCES dossier(id) ON DELETE CASCADE,
    note       TEXT         NOT NULL,
    staff_id   INT          REFERENCES staff(id),
    created_at TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX dossier_return_note_dossier_idx ON dossier_return_note (dossier_id, created_at DESC);

-- Past returns are in the audit log with the note, the admin and the time.
INSERT INTO dossier_return_note (dossier_id, note, staff_id, created_at)
SELECT log.row_id, log.details->>'note', staff.id, log.created_at
FROM audit_logs log
JOIN dossier ON dossier.id = log.row_id
LEFT JOIN staff ON staff.id = log.staff_id
WHERE log.table_name = 'dossier'
  AND log.details->>'decision' = 'return'
  AND COALESCE(log.details->>'note', '') <> '';

-- Returned dossiers with no audit row keep at least their latest note.
INSERT INTO dossier_return_note (dossier_id, note, staff_id, created_at)
SELECT dossier.id, dossier.aa_return_note, dossier.aa_decided_by_staff_id,
       COALESCE(dossier.aa_decided_at, NOW())
FROM dossier
WHERE COALESCE(dossier.aa_return_note, '') <> ''
  AND NOT EXISTS (
      SELECT 1 FROM dossier_return_note existing WHERE existing.dossier_id = dossier.id
  );

-- migrate:down
