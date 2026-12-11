-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- Fall and spring semester dates copied from Banner (saturn.stvterm) by the admin
-- Banner sync. academic_year is the year the fall semester begins, so Spring 2027
-- is academic_year 2026. Review deadlines use only these rows; eligibility
-- estimates fall back to fixed dates for years Banner has not published.
CREATE TABLE academic_term (
    academic_year INT          NOT NULL,
    term          VARCHAR(10)  NOT NULL,
    term_code     VARCHAR(6)   NOT NULL,
    description   VARCHAR(30)  NOT NULL,
    starts_on     DATE         NOT NULL,
    ends_on       DATE         NOT NULL,
    synced_at     TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    PRIMARY KEY (academic_year, term),
    CONSTRAINT chk_academic_term_term CHECK (term IN ('fall', 'spring')),
    CONSTRAINT chk_academic_term_dates CHECK (ends_on >= starts_on)
);

-- migrate:down
