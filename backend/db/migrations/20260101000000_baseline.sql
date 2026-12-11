-- migrate:up
-- The schema as it stood when the project switched to dbmate (before the
-- admin-forward-to-provost columns). Runs only on empty databases.
SET LOCAL lock_timeout = '5s';

CREATE TABLE role (
    id       SERIAL PRIMARY KEY,
    name     VARCHAR(20) NOT NULL UNIQUE,
    is_staff BOOLEAN     NOT NULL
);

CREATE TABLE review_type (
    id   SERIAL PRIMARY KEY,
    type VARCHAR(32) NOT NULL UNIQUE
);

CREATE TABLE dossier_category (
    id         SERIAL PRIMARY KEY,
    label      VARCHAR(128) NOT NULL,
    sort_order INT          NOT NULL
);

CREATE TABLE doc_type (
    id   SERIAL PRIMARY KEY,
    type VARCHAR(16)  NOT NULL UNIQUE,
    mime VARCHAR(128) NOT NULL
);

-- Which school (division) each Banner department code (STVDEPT) rolls into. Banner
-- has no usable division, so the Banner sync sets faculty.division from this table.
CREATE TABLE department_division (
    department_code VARCHAR(10)  PRIMARY KEY,
    division        VARCHAR(148) NOT NULL
);

-- Banner columns are overwritten by the admin Banner sync. has_terminal_degree,
-- role_id, and the advancement opt-in columns belong to this app.
CREATE TABLE faculty (
    id                   SERIAL PRIMARY KEY,
    banner_id            VARCHAR(30)  NOT NULL UNIQUE,
    first_name           VARCHAR(60)  NOT NULL,
    last_name            VARCHAR(60)  NOT NULL,
    email                VARCHAR(148) NOT NULL UNIQUE,
    department           VARCHAR(148),
    division             VARCHAR(148),
    tenure_status        VARCHAR(20),
    role_id              INT          NOT NULL REFERENCES role(id),
    rank                 VARCHAR(30),
    first_hire_date      DATE,
    rank_started_on       DATE,
    tenure_awarded_on    DATE,
    has_terminal_degree   BOOLEAN     NOT NULL DEFAULT FALSE,
    advancement_opt_in    BOOLEAN,
    advancement_opt_in_changed_at TIMESTAMPTZ,
    banner_synced_at     TIMESTAMPTZ,
    badger_id             VARCHAR(16) UNIQUE
);

-- Administrative office on top of faculty_member identity (chair / dean).
-- ended_on IS NULL means the appointment is current.
CREATE TABLE faculty_office (
    id          SERIAL PRIMARY KEY,
    faculty_id  INT NOT NULL REFERENCES faculty(id),
    office      VARCHAR(32) NOT NULL,
    department  VARCHAR(148),
    division    VARCHAR(148),
    started_on  DATE NOT NULL,
    ended_on    DATE,
    CONSTRAINT chk_faculty_office_kind CHECK (
        office IN ('department_chair', 'division_dean')
    )
);

-- Departments can have co-chairs, so one person holds one open chair office.
CREATE UNIQUE INDEX faculty_office_one_chair
  ON faculty_office (faculty_id, department)
  WHERE office = 'department_chair' AND ended_on IS NULL;

CREATE UNIQUE INDEX faculty_office_one_dean
  ON faculty_office (division)
  WHERE office = 'division_dean' AND ended_on IS NULL;

CREATE TABLE staff (
    id                   SERIAL PRIMARY KEY,
    first_name           VARCHAR(64)  NOT NULL,
    last_name            VARCHAR(64)  NOT NULL,
    email                VARCHAR(128) NOT NULL UNIQUE,
    role_id              INT          NOT NULL REFERENCES role(id)
);

-- Admin edits to a faculty member's tenure record sheet. A row replaces the value
-- the sheet builds from faculty and review data; no row means the built value shows.
CREATE TABLE faculty_record_field (
    faculty_id          INT          NOT NULL REFERENCES faculty(id),
    field_key           VARCHAR(48)  NOT NULL,
    value               TEXT         NOT NULL,
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_by_staff_id INT          REFERENCES staff(id),
    PRIMARY KEY (faculty_id, field_key)
);

CREATE TABLE doc (
    id                     SERIAL PRIMARY KEY,
    doctype_id             INT          NOT NULL REFERENCES doc_type(id),
    category_id            INT          NOT NULL REFERENCES dossier_category(id),
    faculty_id             INT          NOT NULL REFERENCES faculty(id),
    name                   VARCHAR(64)  NOT NULL,
    file_path              VARCHAR(512) NOT NULL,
    is_submitted           BOOLEAN      NOT NULL DEFAULT FALSE,
    is_locked              BOOLEAN      NOT NULL DEFAULT FALSE,
    is_sample              BOOLEAN      NOT NULL DEFAULT FALSE,
    file_modified_at       TIMESTAMPTZ,
    created_at             TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    created_by_faculty_id  INT          NOT NULL REFERENCES faculty(id),
    updated_at             TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_by_faculty_id  INT          NOT NULL REFERENCES faculty(id)
);

CREATE TABLE dossier (
    id                  SERIAL PRIMARY KEY,
    faculty_id          INT         NOT NULL REFERENCES faculty(id),
    created_date        DATE        NOT NULL,
    submitted_at        TIMESTAMPTZ,
    training_completed  BOOLEAN     NOT NULL DEFAULT FALSE,
    needs_cycle_choice  BOOLEAN     NOT NULL DEFAULT FALSE,
    -- Academic Affairs completeness review before the FET sees the dossier.
    -- NULL means the dossier has not been sent to Academic Affairs.
    aa_status           VARCHAR(12),
    aa_decided_at       TIMESTAMPTZ,
    aa_decided_by_staff_id INT      REFERENCES staff(id),
    aa_return_note      TEXT,
    -- Manual admin extension; replaces the calendar dossier due date when set.
    due_extended_to     DATE,
    CONSTRAINT chk_dossier_aa_status CHECK (
        aa_status IN ('pending', 'approved', 'returned')
    )
);

CREATE TABLE dossier_doc (
    id          SERIAL PRIMARY KEY,
    dossier_id  INT NOT NULL REFERENCES dossier(id),
    doc_id      INT NOT NULL REFERENCES doc(id)
);

CREATE TABLE dossier_folder (
    id          SERIAL PRIMARY KEY,
    dossier_id  INT NOT NULL REFERENCES dossier(id),
    category_id INT NOT NULL REFERENCES dossier_category(id),
    parent_id   INT REFERENCES dossier_folder(id),
    name        VARCHAR(64) NOT NULL
);

CREATE UNIQUE INDEX dossier_folder_root_name
    ON dossier_folder (dossier_id, category_id, lower(name))
    WHERE parent_id IS NULL;

CREATE UNIQUE INDEX dossier_folder_child_name
    ON dossier_folder (parent_id, lower(name))
    WHERE parent_id IS NOT NULL;

ALTER TABLE doc
ADD COLUMN folder_id INT REFERENCES dossier_folder(id);

CREATE TABLE review (
    id                    SERIAL PRIMARY KEY,
    type_id               INT         NOT NULL REFERENCES review_type(id),
    dossier_id            INT                  REFERENCES dossier(id),
    pres_approve          BOOLEAN,
    pres_changed_at       TIMESTAMPTZ,
    provost_forward       BOOLEAN,
    provost_changed_at    TIMESTAMPTZ,
    bot_approve           BOOLEAN,
    bot_changed_at        TIMESTAMPTZ,
    at_forward            BOOLEAN,
    at_changed_at         TIMESTAMPTZ,
    fet_forward           BOOLEAN     DEFAULT null,
    fet_forward_changed_at TIMESTAMPTZ,
    date_started          DATE        NOT NULL,
    date_due              DATE        NOT NULL,
    target_rank           VARCHAR(30),
    lor_sent_at           TIMESTAMPTZ,
    lor_sent_candidate    BOOLEAN     NOT NULL DEFAULT FALSE,
    lor_sent_chair        BOOLEAN     NOT NULL DEFAULT FALSE,
    lor_sent_dean         BOOLEAN     NOT NULL DEFAULT FALSE,
    -- Manual admin extensions; each replaces that FET step's calendar due date when set.
    letter_due_extended_to   DATE,
    response_due_extended_to DATE,
    packet_due_extended_to   DATE,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_by_faculty_id INT         REFERENCES faculty(id),
    created_by_staff_id   INT         REFERENCES staff(id),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_by_staff_id   INT         REFERENCES staff(id),
    updated_by_faculty_id INT         REFERENCES faculty(id),
    CONSTRAINT chk_review_created_by CHECK (
        created_by_faculty_id IS NOT NULL OR created_by_staff_id IS NOT NULL
    )
);

CREATE TABLE staff_review (
    id                   SERIAL PRIMARY KEY,
    staff_id             INT         NOT NULL REFERENCES staff(id),
    role_id              INT         NOT NULL REFERENCES role(id),
    review_id            INT         NOT NULL REFERENCES review(id)
);

CREATE TABLE fac_review (
    id                     SERIAL PRIMARY KEY,
    fac_id                 INT         NOT NULL REFERENCES faculty(id),
    role_id                INT         NOT NULL REFERENCES role(id),
    review_id              INT         NOT NULL REFERENCES review(id),
    lor_approval_status      BOOLEAN,
    lor_approval_decided_at  TIMESTAMPTZ,
    form_d_ack_status        BOOLEAN,
    form_d_ack_at            TIMESTAMPTZ,
    dossier_reviewed_at      TIMESTAMPTZ,
    comprehensive_prepared_at TIMESTAMPTZ,
    access_ends_at           TIMESTAMPTZ
);

CREATE TABLE review_folder_grant (
    review_id   INT         PRIMARY KEY REFERENCES review(id),
    group_name  TEXT        NOT NULL UNIQUE,
    group_id    INTEGER,
    folder_path TEXT,
    status      TEXT        NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'active', 'revoking', 'revoked', 'failed')),
    share_attempts INT         NOT NULL DEFAULT 0,
    last_error  TEXT,
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE course_observation (
    id                    SERIAL PRIMARY KEY,
    content               TEXT,
    fac_review_id         INT         NOT NULL REFERENCES fac_review(id),
    source                VARCHAR(8)  NOT NULL,
    status                VARCHAR(12) NOT NULL,
    payload               JSONB,
    doc_id                INT         REFERENCES doc(id),
    form_type             VARCHAR(8)  NOT NULL DEFAULT 'c1',
    course_observed       VARCHAR(64),
    observed_on           DATE,
    submitted_at          TIMESTAMPTZ,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_by_faculty_id INT         NOT NULL REFERENCES faculty(id),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_by_faculty_id INT         NOT NULL REFERENCES faculty(id)
);

ALTER TABLE course_observation
ADD CONSTRAINT chk_course_observation_source CHECK (
    source IN ('form', 'file')
);

ALTER TABLE course_observation
ADD CONSTRAINT chk_course_observation_status CHECK (
    status IN ('draft', 'submitted')
);

ALTER TABLE course_observation
ADD CONSTRAINT chk_course_observation_xor CHECK (
    (source = 'form' AND payload IS NOT NULL AND doc_id IS NULL)
    OR (source = 'file' AND doc_id IS NOT NULL AND payload IS NULL)
);

ALTER TABLE course_observation
ADD CONSTRAINT chk_course_observation_form_type CHECK (
    form_type IN ('c1', 'c2', 'c3')
);

CREATE TABLE course_observation_evidence (
    id                    SERIAL PRIMARY KEY,
    course_observation_id INT         NOT NULL REFERENCES course_observation(id) ON DELETE CASCADE,
    criterion_index       INT         NOT NULL CHECK (criterion_index >= 0),
    doc_id                INT         NOT NULL REFERENCES doc(id),
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_by_faculty_id INT         NOT NULL REFERENCES faculty(id)
);

CREATE TABLE comprehensive_review (
    id                    SERIAL PRIMARY KEY,
    review_id             INT         NOT NULL REFERENCES review(id),
    kind                  VARCHAR(12) NOT NULL DEFAULT 'group',
    owner_faculty_id      INT         REFERENCES faculty(id),
    source                VARCHAR(8)  NOT NULL,
    status                VARCHAR(12) NOT NULL,
    payload               JSONB,
    doc_id                INT         REFERENCES doc(id),
    submitted_at          TIMESTAMPTZ,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_by_faculty_id INT         NOT NULL REFERENCES faculty(id),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_by_faculty_id INT         NOT NULL REFERENCES faculty(id)
);

CREATE UNIQUE INDEX uq_comprehensive_review_group
    ON comprehensive_review (review_id)
    WHERE kind = 'group';

CREATE UNIQUE INDEX uq_comprehensive_review_additional
    ON comprehensive_review (review_id, owner_faculty_id)
    WHERE kind = 'additional';

ALTER TABLE comprehensive_review
ADD CONSTRAINT chk_comprehensive_review_kind CHECK (
    kind IN ('group', 'additional')
);

ALTER TABLE comprehensive_review
ADD CONSTRAINT chk_comprehensive_review_owner CHECK (
    (kind = 'group' AND owner_faculty_id IS NULL)
    OR (kind = 'additional' AND owner_faculty_id IS NOT NULL)
);

ALTER TABLE comprehensive_review
ADD CONSTRAINT chk_comprehensive_review_source CHECK (
    source IN ('form', 'file')
);

ALTER TABLE comprehensive_review
ADD CONSTRAINT chk_comprehensive_review_status CHECK (
    status IN ('draft', 'submitted')
);

ALTER TABLE comprehensive_review
ADD CONSTRAINT chk_comprehensive_review_xor CHECK (
    (source = 'form' AND payload IS NOT NULL AND doc_id IS NULL)
    OR (source = 'file' AND doc_id IS NOT NULL AND payload IS NULL)
);

CREATE TABLE response (
    id                     SERIAL PRIMARY KEY,
    content                BYTEA       NOT NULL,
    is_submitted           BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_by_faculty_id  INT         NOT NULL REFERENCES faculty(id),
    updated_at             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_by_faculty_id  INT         NOT NULL REFERENCES faculty(id)
);

CREATE TABLE doc_review (
    id                    SERIAL PRIMARY KEY,
    doc_id                INT                  REFERENCES doc(id),
    review_id             INT         NOT NULL REFERENCES review(id),
    response_id           INT                  REFERENCES response(id),
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_by_faculty_id INT         NOT NULL REFERENCES faculty(id),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_by_faculty_id INT         NOT NULL REFERENCES faculty(id)
);

ALTER TABLE doc_review
ADD CONSTRAINT chk_doc_review_link CHECK (
    doc_id IS NOT NULL OR response_id IS NOT NULL
);

CREATE TABLE audit_logs (
    id           SERIAL PRIMARY KEY,
    staff_id     INT          REFERENCES staff(id) ON DELETE SET NULL,
    faculty_id   INT          REFERENCES faculty(id) ON DELETE SET NULL,
    role_id      INT          REFERENCES role(id) ON DELETE SET NULL,
    person_name  VARCHAR(128) NOT NULL,
    action       VARCHAR(16)  NOT NULL,
    table_name   VARCHAR(32)  NOT NULL,
    row_id       INT,
    summary      TEXT         NOT NULL,
    details      JSONB,
    is_unusual   BOOLEAN      NOT NULL DEFAULT FALSE,
    unusual_reasons TEXT[]    NOT NULL DEFAULT '{}',
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

ALTER TABLE audit_logs
ADD CONSTRAINT chk_audit_logs_staff CHECK (
    staff_id IS NULL OR faculty_id IS NULL
);

ALTER TABLE audit_logs
ADD CONSTRAINT chk_audit_logs_action CHECK (
    action IN ('view', 'add', 'edit', 'remove', 'sync')
);

CREATE INDEX audit_logs_created_at_idx
    ON audit_logs (created_at DESC);

CREATE INDEX audit_logs_action_created_at_idx
    ON audit_logs (action, created_at DESC);

CREATE INDEX audit_logs_table_row_idx
    ON audit_logs (table_name, row_id);

CREATE INDEX audit_logs_faculty_id_created_at_idx
    ON audit_logs (faculty_id, created_at DESC);

CREATE INDEX audit_logs_staff_id_created_at_idx
    ON audit_logs (staff_id, created_at DESC);

CREATE INDEX audit_logs_role_id_created_at_idx
    ON audit_logs (role_id, created_at DESC);

CREATE INDEX audit_logs_unusual_created_at_idx
    ON audit_logs (created_at DESC)
    WHERE is_unusual;

CREATE FUNCTION reject_audit_logs_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION 'audit_logs is append-only';
END;
$$;

CREATE TRIGGER trg_audit_logs_append_only
    BEFORE UPDATE OR DELETE ON audit_logs
    FOR EACH ROW
    EXECUTE FUNCTION reject_audit_logs_mutation();

ALTER TABLE review
ADD CONSTRAINT chk_review_accessor CHECK (
    updated_by_staff_id IS NOT NULL OR updated_by_faculty_id IS NOT NULL
);

CREATE TABLE sharepoint_access_test (
    id UUID PRIMARY KEY,
    created_by TEXT NOT NULL,
    reviewers JSONB NOT NULL,
    group_name TEXT NOT NULL UNIQUE,
    group_id INTEGER,
    folder_path TEXT,
    status TEXT NOT NULL DEFAULT 'provisioning'
        CHECK (status IN ('provisioning', 'active', 'revoking', 'revoked', 'deleting', 'deleted', 'failed')),
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_error TEXT
);

CREATE TABLE auth_session (
    id_hash            CHAR(64)     PRIMARY KEY,
    subject            TEXT,
    access_token       TEXT         NOT NULL,
    refresh_token      TEXT         NOT NULL DEFAULT '',
    id_token           TEXT         NOT NULL DEFAULT '',
    access_expires_at  TIMESTAMPTZ  NOT NULL,
    expires_at         TIMESTAMPTZ  NOT NULL,
    active_role        VARCHAR(64),
    active_faculty_id  INT          REFERENCES faculty(id) ON DELETE SET NULL,
    active_staff_id    INT          REFERENCES staff(id) ON DELETE SET NULL,
    active_review_id   INT          REFERENCES review(id) ON DELETE SET NULL,
    active_dossier_id  INT          REFERENCES dossier(id) ON DELETE SET NULL,
    created_at         TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX auth_session_expires_at_idx
    ON auth_session (expires_at);

CREATE INDEX auth_session_subject_idx
    ON auth_session (subject);

-- migrate:down
