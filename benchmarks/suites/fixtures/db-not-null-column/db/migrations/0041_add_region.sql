-- Runs in the pre-deploy hook of the release that ships app v2.
ALTER TABLE accounts ADD COLUMN region TEXT NOT NULL;
