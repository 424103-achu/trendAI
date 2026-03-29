-- Run automatically by Docker on first postgres start
CREATE EXTENSION IF NOT EXISTS vector;

-- pgvector index for trend similarity search
-- (created after SQLAlchemy creates the trends table)
-- Run manually after first app startup:
-- CREATE INDEX ON trends USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
