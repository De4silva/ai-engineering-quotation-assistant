-- Additive private export journal. Pending bytes/ID survive ambiguous upload failures.
CREATE TABLE IF NOT EXISTS quotation_app.exports (
    quote_id uuid NOT NULL REFERENCES quotation_app.quotations(quote_id),
    revision integer NOT NULL CHECK (revision > 0),
    file_id text NOT NULL UNIQUE,
    filename text NOT NULL,
    payload bytea NOT NULL CHECK (octet_length(payload) <= 5000000),
    sha256 text NOT NULL,
    status text NOT NULL CHECK (status IN ('pending','complete')),
    created_by text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    completed_at timestamptz,
    PRIMARY KEY (quote_id, revision)
);
REVOKE ALL ON quotation_app.exports FROM PUBLIC;
