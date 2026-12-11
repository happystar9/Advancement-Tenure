-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- Every lookup already ignores case, so two rows whose emails differ only by case
-- would be the same login. Stored emails become lowercase and uniqueness ignores case.
-- This fails if two such rows already exist: merge them first.
UPDATE faculty SET email = LOWER(email) WHERE email <> LOWER(email);
UPDATE staff SET email = LOWER(email) WHERE email <> LOWER(email);

CREATE UNIQUE INDEX faculty_email_lower_key ON faculty (LOWER(email));
CREATE UNIQUE INDEX staff_email_lower_key ON staff (LOWER(email));

ALTER TABLE faculty DROP CONSTRAINT faculty_email_key;
ALTER TABLE staff DROP CONSTRAINT staff_email_key;

-- The day a faculty member left the college, set when an admin confirms a Banner
-- "departed" conflict. NULL means they are still here.
ALTER TABLE faculty ADD COLUMN left_on DATE;

-- departed: someone Banner used to send is missing from a pull.
-- returned: someone marked as left is back in a pull.
ALTER TABLE banner_conflict DROP CONSTRAINT chk_banner_conflict_kind;
ALTER TABLE banner_conflict ADD CONSTRAINT chk_banner_conflict_kind CHECK (
    kind IN ('field', 'office', 'new_person', 'email_collision', 'departed', 'returned')
);

ALTER TABLE banner_conflict DROP CONSTRAINT chk_banner_conflict_resolution;
ALTER TABLE banner_conflict ADD CONSTRAINT chk_banner_conflict_resolution CHECK (
    resolution IS NULL OR resolution IN (
        'use_banner', 'keep_ours', 'add', 'same_person', 'ignored',
        'cleared', 'edited', 'reverted', 'mark_left', 'mark_returned'
    )
);

-- migrate:down
DELETE FROM banner_conflict
WHERE kind IN ('departed', 'returned') OR resolution IN ('mark_left', 'mark_returned');

ALTER TABLE banner_conflict DROP CONSTRAINT chk_banner_conflict_resolution;
ALTER TABLE banner_conflict ADD CONSTRAINT chk_banner_conflict_resolution CHECK (
    resolution IS NULL OR resolution IN (
        'use_banner', 'keep_ours', 'add', 'same_person', 'ignored',
        'cleared', 'edited', 'reverted'
    )
);

ALTER TABLE banner_conflict DROP CONSTRAINT chk_banner_conflict_kind;
ALTER TABLE banner_conflict ADD CONSTRAINT chk_banner_conflict_kind CHECK (
    kind IN ('field', 'office', 'new_person', 'email_collision')
);

ALTER TABLE faculty DROP COLUMN left_on;

ALTER TABLE staff ADD CONSTRAINT staff_email_key UNIQUE (email);
ALTER TABLE faculty ADD CONSTRAINT faculty_email_key UNIQUE (email);

DROP INDEX staff_email_lower_key;
DROP INDEX faculty_email_lower_key;
