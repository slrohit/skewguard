-- Proposed migration, intended to run in the same release as app v2.
ALTER TABLE invoice RENAME COLUMN amount_minor TO amount;
