CREATE SCHEMA IF NOT EXISTS quotation_app;
REVOKE ALL ON SCHEMA quotation_app FROM PUBLIC;
CREATE TABLE IF NOT EXISTS quotation_app.schema_versions (
  version integer PRIMARY KEY,
  installed_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS quotation_app.master_catalog (
  singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
  payload jsonb NOT NULL
);
CREATE TABLE IF NOT EXISTS quotation_app.quotations (
  quote_id uuid PRIMARY KEY,
  current_revision integer NOT NULL CHECK (current_revision > 0),
  payload jsonb NOT NULL,
  updated_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO quotation_app.schema_versions(version) VALUES (1) ON CONFLICT DO NOTHING;
