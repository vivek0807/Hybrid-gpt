CREATE DATABASE custom_agent;
SELECT version();

CREATE EXTENSION vector;

SELECT extname, extversion
FROM pg_extension
WHERE extname = 'vector';

CREATE SCHEMA IF NOT EXISTS custom_agent;

CREATE TABLE IF NOT EXISTS custom_agent.memory_chunks (
    chunk_id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    source_path TEXT NOT NULL,
    file_name TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    character_count INTEGER NOT NULL,
    embedding VECTOR(1024) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT memory_chunks_chunk_index_check
        CHECK (chunk_index >= 0),

    CONSTRAINT memory_chunks_character_count_check
        CHECK (character_count >= 0)
);

SELECT
    a.attname,
    format_type(a.atttypid, a.atttypmod)
FROM pg_attribute a
JOIN pg_class c
    ON a.attrelid = c.oid
JOIN pg_namespace n
    ON c.relnamespace = n.oid
WHERE n.nspname = 'custom_agent'
  AND c.relname = 'memory_chunks'
  AND a.attname = 'embedding';