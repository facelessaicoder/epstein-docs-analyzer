-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Files table: stores metadata for all discovered files
CREATE TABLE files (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_path TEXT NOT NULL UNIQUE,
    file_name TEXT NOT NULL,
    file_type TEXT NOT NULL,
    file_size BIGINT NOT NULL,
    mime_type TEXT,
    hash_sha256 TEXT,
    discovered_at TIMESTAMP DEFAULT NOW(),
    modified_at TIMESTAMP,
    created_at TIMESTAMP,
    status TEXT DEFAULT 'discovered', -- discovered, processing, completed, failed
    error_message TEXT,
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX idx_file_path ON files(file_path);
CREATE INDEX idx_file_type ON files(file_type);
CREATE INDEX idx_status ON files(status);
CREATE INDEX idx_discovered_at ON files(discovered_at);

-- Processing stages table: tracks multi-stage processing
CREATE TABLE processing_stages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES files(id) ON DELETE CASCADE,
    stage_name TEXT NOT NULL, -- ocr, excel_parse, video_extract, embedding, etc.
    status TEXT DEFAULT 'pending', -- pending, in_progress, completed, failed
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    output_data JSONB DEFAULT '{}'::jsonb,
    UNIQUE(file_id, stage_name)
);

CREATE INDEX idx_file_stage ON processing_stages(file_id, stage_name);
CREATE INDEX idx_stage_status ON processing_stages(stage_name, status);

-- Extracted content table: stores text and data from files
CREATE TABLE extracted_content (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES files(id) ON DELETE CASCADE,
    content_type TEXT NOT NULL, -- text, ocr_text, table_data, metadata, etc.
    content TEXT,
    content_data JSONB,
    page_number INTEGER,
    position_info JSONB,
    extracted_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_file_content ON extracted_content(file_id, content_type);
CREATE INDEX idx_content_search ON extracted_content(content);

-- Create full-text search index
CREATE INDEX idx_content_fts ON extracted_content USING GIN (to_tsvector('english', content));

-- Embeddings table: vector embeddings for semantic search
CREATE TABLE embeddings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    content_id UUID REFERENCES extracted_content(id) ON DELETE CASCADE,
    file_id UUID REFERENCES files(id) ON DELETE CASCADE,
    embedding vector(768), -- nomic-embed-text produces 768-dim vectors
    chunk_text TEXT,
    chunk_index INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_file_embeddings ON embeddings(file_id);
CREATE INDEX idx_content_embeddings ON embeddings(content_id);

-- Create vector similarity search index (HNSW for fast approximate search)
CREATE INDEX idx_embeddings_vector ON embeddings USING hnsw (embedding vector_cosine_ops);

-- Images table: extracted images from documents
CREATE TABLE images (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES files(id) ON DELETE CASCADE,
    image_path TEXT NOT NULL,
    image_type TEXT, -- embedded, photo, screenshot, etc.
    source_page INTEGER,
    width INTEGER,
    height INTEGER,
    ocr_text TEXT,
    analysis TEXT,
    extracted_at TIMESTAMP DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX idx_file_images ON images(file_id);

-- Excel sheets table: tracks individual sheets in Excel files
CREATE TABLE excel_sheets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES files(id) ON DELETE CASCADE,
    sheet_name TEXT NOT NULL,
    sheet_index INTEGER NOT NULL,
    row_count INTEGER,
    col_count INTEGER,
    has_images BOOLEAN DEFAULT FALSE,
    data JSONB, -- Store smaller sheets directly
    csv_path TEXT, -- For larger sheets, store as CSV
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_file_sheets ON excel_sheets(file_id);

-- Video frames table: extracted frames from videos
CREATE TABLE video_frames (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES files(id) ON DELETE CASCADE,
    frame_path TEXT NOT NULL,
    timestamp_seconds DECIMAL,
    frame_number INTEGER,
    width INTEGER,
    height INTEGER,
    ocr_text TEXT,
    analysis TEXT,
    extracted_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_file_frames ON video_frames(file_id);
CREATE INDEX idx_frame_timestamp ON video_frames(file_id, timestamp_seconds);

-- Search history and Q&A logs
CREATE TABLE search_queries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    query TEXT NOT NULL,
    query_type TEXT, -- keyword, semantic, llm_qa
    results_count INTEGER,
    response TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    execution_time_ms INTEGER
);

CREATE INDEX idx_query_time ON search_queries(created_at);

-- Function to update file status based on processing stages
CREATE OR REPLACE FUNCTION update_file_status()
RETURNS TRIGGER AS $$
BEGIN
    -- If any stage failed, mark file as failed
    IF NEW.status = 'failed' THEN
        UPDATE files SET status = 'failed', error_message = NEW.error_message
        WHERE id = NEW.file_id;
    -- If all required stages completed, mark file as completed
    ELSIF NEW.status = 'completed' THEN
        UPDATE files SET status = 'completed'
        WHERE id = NEW.file_id
        AND NOT EXISTS (
            SELECT 1 FROM processing_stages
            WHERE file_id = NEW.file_id
            AND status NOT IN ('completed', 'skipped')
        );
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_file_status
AFTER UPDATE ON processing_stages
FOR EACH ROW
EXECUTE FUNCTION update_file_status();

-- Create views for easy querying
CREATE VIEW v_processing_summary AS
SELECT
    f.id,
    f.file_name,
    f.file_type,
    f.status as file_status,
    COUNT(ps.id) as total_stages,
    COUNT(CASE WHEN ps.status = 'completed' THEN 1 END) as completed_stages,
    COUNT(CASE WHEN ps.status = 'failed' THEN 1 END) as failed_stages,
    COUNT(CASE WHEN ps.status = 'pending' THEN 1 END) as pending_stages,
    f.discovered_at,
    MAX(ps.completed_at) as last_processed_at
FROM files f
LEFT JOIN processing_stages ps ON f.id = ps.file_id
GROUP BY f.id, f.file_name, f.file_type, f.status, f.discovered_at;

-- Stats view
CREATE VIEW v_statistics AS
SELECT
    COUNT(*) as total_files,
    COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_files,
    COUNT(CASE WHEN status = 'processing' THEN 1 END) as processing_files,
    COUNT(CASE WHEN status = 'failed' THEN 1 END) as failed_files,
    SUM(file_size) as total_size_bytes,
    COUNT(DISTINCT file_type) as unique_file_types
FROM files;

COMMENT ON TABLE files IS 'Master table for all discovered files';
COMMENT ON TABLE processing_stages IS 'Tracks multi-stage processing pipeline for each file';
COMMENT ON TABLE extracted_content IS 'All extracted text and structured data';
COMMENT ON TABLE embeddings IS 'Vector embeddings for semantic search';
