-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- Once A&T sends a packet on, the Provost and President start at Recommend and
-- only act to mark Not recommend. A NULL *_changed_at marks a default nobody chose yet.
-- Bring packets already waiting with them onto that rule.
UPDATE review
SET provost_forward = TRUE
WHERE at_forward = TRUE
  AND provost_changed_at IS NULL
  AND provost_forward IS DISTINCT FROM TRUE;

-- A Provost who already marked Not recommend leaves the President to choose.
UPDATE review
SET pres_approve = TRUE
WHERE at_forward = TRUE
  AND provost_forward = TRUE
  AND pres_changed_at IS NULL
  AND pres_approve IS DISTINCT FROM TRUE;

-- migrate:down
-- The old flow never set these without a decision time, so a default is a value with no time.
UPDATE review SET pres_approve = NULL WHERE pres_changed_at IS NULL AND pres_approve IS NOT NULL;
UPDATE review SET provost_forward = NULL WHERE provost_changed_at IS NULL AND provost_forward IS NOT NULL;
