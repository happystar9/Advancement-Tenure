-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- When the candidate's finished dossier (submitted and approved by Academic Affairs) was
-- copied into the review folder in SharePoint. NULL means it has not been copied yet.
ALTER TABLE review
    ADD COLUMN dossier_copied_at TIMESTAMPTZ;

-- migrate:down
ALTER TABLE review
    DROP COLUMN dossier_copied_at;
