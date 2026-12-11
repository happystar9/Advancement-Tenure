-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- Per faculty field, what Banner last sent and the Banner value an admin last decided
-- on. A pull flags a field when our value differs from Banner's and Banner's value is
-- not the acknowledged one. Values are normalized text ('' for blank, dates as
-- YYYY-MM-DD); acknowledged_banner_value NULL means nobody has decided yet.
-- Office fields use the keys department_chair and division_dean.
CREATE TABLE faculty_field_sync (
    faculty_id                INT          NOT NULL REFERENCES faculty(id),
    field                     VARCHAR(32)  NOT NULL,
    is_custom                 BOOLEAN      NOT NULL DEFAULT FALSE,
    last_banner_value         TEXT,
    acknowledged_banner_value TEXT,
    updated_at                TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_by_staff_id       INT          REFERENCES staff(id),
    PRIMARY KEY (faculty_id, field)
);

-- One row per thing an admin has to decide after a Banner pull. Resolved rows stay
-- as history; an ignored person stays ignored until an admin restores the row.
CREATE TABLE banner_conflict (
    id                   SERIAL       PRIMARY KEY,
    kind                 VARCHAR(20)  NOT NULL,
    banner_id            VARCHAR(30)  NOT NULL,
    faculty_id           INT          REFERENCES faculty(id),
    field                VARCHAR(32)  NOT NULL DEFAULT '',
    our_value            TEXT,
    banner_value         TEXT,
    banner_row           JSONB,
    status               VARCHAR(10)  NOT NULL DEFAULT 'open',
    resolution           VARCHAR(20),
    detected_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    resolved_at          TIMESTAMPTZ,
    resolved_by_staff_id INT          REFERENCES staff(id),
    CONSTRAINT chk_banner_conflict_kind CHECK (
        kind IN ('field', 'office', 'new_person', 'email_collision')
    ),
    CONSTRAINT chk_banner_conflict_status CHECK (status IN ('open', 'resolved')),
    CONSTRAINT chk_banner_conflict_resolution CHECK (
        resolution IS NULL OR resolution IN (
            'use_banner', 'keep_ours', 'add', 'same_person', 'ignored',
            'cleared', 'edited', 'reverted'
        )
    )
);

CREATE UNIQUE INDEX banner_conflict_one_open
  ON banner_conflict (kind, banner_id, field)
  WHERE status = 'open';

CREATE INDEX banner_conflict_status_idx ON banner_conflict (status, resolution);

-- migrate:down
