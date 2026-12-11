-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- An online form saves a PDF copy to its review folder in SharePoint when it is
-- submitted. The path is where that copy lives, and the hash is of the content it
-- was made from, so the copy is only replaced when the form actually changed.
ALTER TABLE course_observation
    ADD COLUMN pdf_path VARCHAR(512),
    ADD COLUMN pdf_hash VARCHAR(64);

ALTER TABLE comprehensive_review
    ADD COLUMN pdf_path VARCHAR(512),
    ADD COLUMN pdf_hash VARCHAR(64);

ALTER TABLE review
    ADD COLUMN at_synopsis_pdf_path VARCHAR(512),
    ADD COLUMN at_synopsis_pdf_hash VARCHAR(64);

-- migrate:down
ALTER TABLE review
    DROP COLUMN at_synopsis_pdf_hash,
    DROP COLUMN at_synopsis_pdf_path;

ALTER TABLE comprehensive_review
    DROP COLUMN pdf_hash,
    DROP COLUMN pdf_path;

ALTER TABLE course_observation
    DROP COLUMN pdf_hash,
    DROP COLUMN pdf_path;
