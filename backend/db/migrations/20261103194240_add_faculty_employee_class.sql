-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- Banner's employee class (adjunct, full-time faculty, ...). The Banner pull now
-- brings in everyone with an active faculty record, not only tenured and tenure-track.
ALTER TABLE faculty ADD COLUMN employee_class VARCHAR(60);

-- migrate:down
