-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- A FET member taken off a team keeps their row, and the work linked to it, marked as removed.
ALTER TABLE fac_review ADD COLUMN removed_at TIMESTAMPTZ;


-- migrate:down
ALTER TABLE fac_review DROP COLUMN removed_at;
