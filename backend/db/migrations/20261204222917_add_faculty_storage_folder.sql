-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- The SharePoint folder that holds a faculty member's files. It is chosen once and never
-- rebuilt from their name, so two people with the same name never share a folder and a
-- name change never starts a new one. The app fills it in the first time it needs it,
-- as the person's name and a random 6-digit number. SharePoint paths ignore case.
ALTER TABLE faculty ADD COLUMN storage_folder VARCHAR(160);

CREATE UNIQUE INDEX faculty_storage_folder_key ON faculty (LOWER(storage_folder));

-- Someone whose files and shares all sit under one top folder that nobody else uses
-- keeps that folder, so their files never move. Everyone else is left empty: the app
-- gives them a new folder and moves their files into it.
WITH owned_path AS (
    SELECT doc.faculty_id, doc.file_path AS path
    FROM doc
    UNION ALL
    SELECT dossier.faculty_id, review.at_synopsis_pdf_path
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    UNION ALL
    SELECT dossier.faculty_id, comprehensive_review.pdf_path
    FROM comprehensive_review
    JOIN review ON review.id = comprehensive_review.review_id
    JOIN dossier ON dossier.id = review.dossier_id
    UNION ALL
    SELECT dossier.faculty_id, course_observation.pdf_path
    FROM course_observation
    JOIN fac_review ON fac_review.id = course_observation.fac_review_id
    JOIN review ON review.id = fac_review.review_id
    JOIN dossier ON dossier.id = review.dossier_id
    UNION ALL
    SELECT dossier.faculty_id, review_folder_grant.folder_path
    FROM review_folder_grant
    JOIN review ON review.id = review_folder_grant.review_id
    JOIN dossier ON dossier.id = review.dossier_id
),
top_folder AS (
    SELECT DISTINCT faculty_id, SPLIT_PART(path, '/', 1) AS folder
    FROM owned_path
    WHERE path LIKE '_%/%'
),
only_folder AS (
    SELECT faculty_id, MIN(folder) AS folder
    FROM top_folder
    GROUP BY faculty_id
    HAVING COUNT(*) = 1
)
UPDATE faculty
SET storage_folder = only_folder.folder
FROM only_folder
WHERE faculty.id = only_folder.faculty_id
  AND NOT EXISTS (
      SELECT 1
      FROM top_folder other
      WHERE LOWER(other.folder) = LOWER(only_folder.folder)
        AND other.faculty_id <> only_folder.faculty_id
  );

-- migrate:down
DROP INDEX faculty_storage_folder_key;

ALTER TABLE faculty DROP COLUMN storage_folder;
