-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- Course sections from Banner, one row per section a person is assigned to. Banner
-- owns this data: every Banner pull replaces it, and the app never edits it, so a
-- wrong section is fixed in Banner. Keyed by Banner ID so a person's courses are
-- there as soon as an admin adds them from a pull.
CREATE TABLE banner_course (
    banner_id             VARCHAR(30) NOT NULL,
    term_code             TEXT        NOT NULL,
    crn                   TEXT        NOT NULL,
    term_description      TEXT,
    start_date            DATE,
    subject_code          TEXT,
    course_number         TEXT,
    section_number        TEXT,
    course_title          TEXT,
    schedule_type         TEXT,
    section_status        TEXT,
    enrollment            INT,
    max_enrollment        INT,
    is_primary_instructor BOOLEAN     NOT NULL DEFAULT FALSE,
    synced_at             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (banner_id, term_code, crn)
);

-- migrate:down
