-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- An admin can end a review before its final decision. The reason is optional.
ALTER TABLE review
    ADD COLUMN ended_early_at          TIMESTAMPTZ,
    ADD COLUMN ended_early_by_staff_id INT REFERENCES staff(id),
    ADD COLUMN ended_early_reason      TEXT;


-- migrate:down
ALTER TABLE review
    DROP COLUMN ended_early_reason,
    DROP COLUMN ended_early_by_staff_id,
    DROP COLUMN ended_early_at;
