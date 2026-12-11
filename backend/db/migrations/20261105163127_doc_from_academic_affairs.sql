-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- Marks dossier files Academic Affairs uploaded for a faculty member, such as
-- MOUs/LOAs and annual evaluations. Faculty see these read-only.
ALTER TABLE doc
    ADD COLUMN is_from_academic_affairs BOOLEAN NOT NULL DEFAULT FALSE;

-- Only Academic Affairs has ever been able to add MOUs/LOAs.
UPDATE doc
SET is_from_academic_affairs = TRUE
WHERE category_id IN (
    SELECT id FROM dossier_category WHERE label IN ('MOUs/LOAs', 'MOU/LOA')
);

-- migrate:down
ALTER TABLE doc
    DROP COLUMN is_from_academic_affairs;
