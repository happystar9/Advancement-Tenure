-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- A SharePoint share sync claims its row until sync_claimed_until instead of holding
-- a row lock open across slow Graph calls. A sync asked for while the row is claimed
-- sets should_resync, and the access worker runs it once the claim ends.
ALTER TABLE review_folder_grant
    ADD COLUMN sync_claimed_until TIMESTAMPTZ,
    ADD COLUMN should_resync BOOLEAN DEFAULT FALSE;

-- migrate:down
ALTER TABLE review_folder_grant
    DROP COLUMN should_resync,
    DROP COLUMN sync_claimed_until;
