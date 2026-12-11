-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

ALTER TABLE review
    ADD COLUMN at_recommend BOOLEAN,
    ADD COLUMN at_recommend_changed_at TIMESTAMPTZ,
    ADD COLUMN at_synopsis TEXT;

-- Packets A&T already sent on carry a recorded recommendation, since the admin
-- can only send a packet to the Provost after A&T recommends it or not.
UPDATE review
SET at_recommend = TRUE,
    at_recommend_changed_at = COALESCE(at_changed_at, updated_at)
WHERE at_forward = TRUE
  AND at_recommend IS NULL;

-- migrate:down
