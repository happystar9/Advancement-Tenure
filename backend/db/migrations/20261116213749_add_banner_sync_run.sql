-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- One row per Banner pull, from the admin button or the nightly schedule. The row
-- is written as 'running' before Banner is queried, so the schedule counts today as
-- tried even if the pull, or saving its outcome, fails. A row left 'running' means
-- the backend stopped mid-pull.
CREATE TABLE banner_sync_run (
    id             SERIAL      PRIMARY KEY,
    trigger        TEXT        NOT NULL CHECK (trigger IN ('manual', 'scheduled')),
    status         TEXT        NOT NULL CHECK (status IN ('running', 'succeeded', 'failed')),
    started_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at    TIMESTAMPTZ,
    faculty_pulled INT,
    courses_pulled INT,
    message        TEXT
);

CREATE INDEX banner_sync_run_started_at_idx ON banner_sync_run (trigger, started_at DESC);

-- migrate:down
DROP TABLE banner_sync_run;
