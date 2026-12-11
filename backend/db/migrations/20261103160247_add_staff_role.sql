-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- The staff roles a person holds. One staff member can hold several (admin and
-- provost), and a revoked grant stays as history; revoked_at IS NULL means current.
-- staff.role_id is no longer read by the app and is dropped in a later release.
-- Backfilled rows have no granted_at or granted_by because nobody recorded them.
CREATE TABLE staff_role (
    id                  SERIAL      PRIMARY KEY,
    staff_id            INT         NOT NULL REFERENCES staff(id),
    role_id             INT         NOT NULL REFERENCES role(id),
    granted_at          TIMESTAMPTZ DEFAULT NOW(),
    granted_by_staff_id INT         REFERENCES staff(id),
    revoked_at          TIMESTAMPTZ,
    revoked_by_staff_id INT         REFERENCES staff(id),
    CONSTRAINT chk_staff_role_revoked_by CHECK (
        revoked_by_staff_id IS NULL OR revoked_at IS NOT NULL
    )
);

CREATE UNIQUE INDEX staff_role_one_active
  ON staff_role (staff_id, role_id)
  WHERE revoked_at IS NULL;

CREATE INDEX staff_role_role_id_idx ON staff_role (role_id) WHERE revoked_at IS NULL;

INSERT INTO staff_role (staff_id, role_id, granted_at)
SELECT id, role_id, NULL FROM staff;

-- migrate:down
