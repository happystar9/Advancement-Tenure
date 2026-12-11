-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';

-- When the FET lead replaced a letter that had already been shared. NULL means never revised.
ALTER TABLE review ADD COLUMN lor_revised_at TIMESTAMPTZ;

-- When a letter response was set aside because the letter it answered was revised.
-- NULL means it is the author's current response; set rows stay readable as previous responses.
ALTER TABLE response ADD COLUMN superseded_at TIMESTAMPTZ;

-- migrate:down
