-- 1. Sources table: tracks where data comes from (e.g., data.gov.in API, manual PDF upload)
CREATE TABLE IF NOT EXISTS sources (
    source_id SERIAL PRIMARY KEY,
    source_name VARCHAR(255) NOT NULL,
    source_type VARCHAR(50) NOT NULL, -- e.g., 'API', 'CSV', 'PDF_UPLOAD'
    base_url TEXT,
    license_info TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Documents table: stores normalized government records
CREATE TABLE IF NOT EXISTS documents (
    document_id SERIAL PRIMARY KEY,
    source_id INTEGER NOT NULL REFERENCES sources(source_id) ON DELETE RESTRICT,
    title TEXT NOT NULL,
    issuing_organization TEXT,
    category VARCHAR(100),
    publication_date DATE,
    summary TEXT,
    source_url TEXT UNIQUE,              -- prevents duplicate URLs
    content_hash VARCHAR(64) UNIQUE,     -- SHA-256 hash to prevent duplicate content
    full_text TEXT,
    extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Extraction jobs table: tracks ingestion runs, counts, and failures
CREATE TABLE IF NOT EXISTS extraction_jobs (
    job_id SERIAL PRIMARY KEY,
    source_id INTEGER NOT NULL REFERENCES sources(source_id) ON DELETE CASCADE,
    status VARCHAR(50) NOT NULL,         -- e.g., 'RUNNING', 'SUCCESS', 'FAILED'
    records_processed INTEGER DEFAULT 0,
    error_summary TEXT,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- Indexes to speed up your Streamlit search and filter queries later
CREATE INDEX IF NOT EXISTS idx_documents_category ON documents(category);
CREATE INDEX IF NOT EXISTS idx_documents_pub_date ON documents(publication_date);
CREATE INDEX IF NOT EXISTS idx_documents_org ON documents(issuing_organization);
