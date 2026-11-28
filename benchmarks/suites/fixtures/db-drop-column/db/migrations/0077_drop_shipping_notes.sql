-- Runs as the pre-deploy step of the v2 release.
ALTER TABLE orders DROP COLUMN shipping_notes;
