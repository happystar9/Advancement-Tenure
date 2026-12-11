-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- One row per daily summary email sent to one person.
CREATE TABLE email_summary (
    id              SERIAL      PRIMARY KEY,
    recipient_email TEXT        NOT NULL CHECK (recipient_email = LOWER(recipient_email)),
    summary_date    DATE        NOT NULL,
    status          TEXT        NOT NULL DEFAULT 'pending'
                                CHECK (status IN ('pending', 'sent', 'skipped', 'failed')),
    attempts        INT         NOT NULL DEFAULT 0,
    last_error      TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    sent_at         TIMESTAMPTZ,
    UNIQUE (recipient_email, summary_date)
);

-- Every notification and reminder the app decides to send, whether it goes out on its
-- own or inside a daily summary. dedupe_key stops the same email from being queued
-- twice. 'skipped' means sending was turned off when it came due; it is never sent later.
CREATE TABLE email_message (
    id              SERIAL      PRIMARY KEY,
    dedupe_key      TEXT        NOT NULL UNIQUE,
    email_code      TEXT        NOT NULL,
    kind            TEXT        NOT NULL CHECK (kind IN ('notification', 'reminder')),
    delivery        TEXT        NOT NULL CHECK (delivery IN ('immediate', 'summary')),
    recipient_email TEXT        NOT NULL CHECK (recipient_email = LOWER(recipient_email)),
    recipient_name  TEXT,
    review_id       INT         REFERENCES review (id) ON DELETE SET NULL,
    subject         TEXT        NOT NULL,
    content         JSONB       NOT NULL,
    status          TEXT        NOT NULL DEFAULT 'pending'
                                CHECK (status IN ('pending', 'sent', 'skipped', 'failed')),
    attempts        INT         NOT NULL DEFAULT 0,
    last_error      TEXT,
    summary_id      INT         REFERENCES email_summary (id) ON DELETE SET NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    sent_at         TIMESTAMPTZ
);

CREATE INDEX email_message_pending_idx ON email_message (delivery, recipient_email) WHERE status = 'pending';

-- One row per weekday the daily summary run started, so it runs once per day across
-- every backend instance.
CREATE TABLE email_summary_run (
    run_date    DATE        PRIMARY KEY,
    started_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ
);

-- Settings Academic Affairs has changed from their defaults. A missing key uses the
-- default in code.
CREATE TABLE email_setting (
    key                 TEXT        PRIMARY KEY,
    value               TEXT        NOT NULL,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_by_staff_id INT         REFERENCES staff (id) ON DELETE SET NULL
);

-- How each person wants notification emails. A missing row means 'immediate'.
CREATE TABLE email_preference (
    email      TEXT        PRIMARY KEY CHECK (email = LOWER(email)),
    delivery   TEXT        NOT NULL CHECK (delivery IN ('immediate', 'summary')),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- migrate:down
DROP TABLE email_preference;
DROP TABLE email_setting;
DROP TABLE email_summary_run;
DROP TABLE email_message;
DROP TABLE email_summary;
