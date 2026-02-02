-- Database initialization script for Task Management App
-- This script runs after database creation by POSTGRES_DB env var

-- Enable UUID extension if needed for future use
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Grant all privileges to the task user
GRANT ALL PRIVILEGES ON DATABASE taskdb TO taskuser;
