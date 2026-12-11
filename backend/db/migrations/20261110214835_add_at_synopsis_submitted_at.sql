-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- When A&T submitted its letter. NULL means it is still a draft only A&T can see.
ALTER TABLE review ADD COLUMN at_synopsis_submitted_at TIMESTAMPTZ;

-- Letters written before drafts existed were already shared, so they count as submitted.
UPDATE review r
SET at_synopsis_submitted_at = r.updated_at
WHERE r.at_synopsis_submitted_at IS NULL
  AND (
    r.at_synopsis IS NOT NULL
    OR EXISTS (
      SELECT 1
      FROM doc_review dr
      JOIN doc ON doc.id = dr.doc_id
      JOIN dossier_category dc ON dc.id = doc.category_id
      WHERE dr.review_id = r.id AND dc.label = 'A&T interview synopsis'
    )
  );

-- migrate:down
