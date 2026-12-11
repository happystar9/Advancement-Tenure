-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- The title of the person's primary job in Banner (e.g. "Associate Professor, Dean").
-- Shown to admins as a hint when Banner sends no rank. Written by every Banner pull.
ALTER TABLE faculty ADD COLUMN banner_job_title VARCHAR(148);

-- migrate:down
