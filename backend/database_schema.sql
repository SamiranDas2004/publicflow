-- Create database (run this first if database doesn't exist)
CREATE DATABASE IF NOT EXISTS publicflow;
USE publicflow;

-- Users table to store user information and OAuth tokens
CREATE TABLE users (
    id VARCHAR(255) PRIMARY KEY,
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- LinkedIn OAuth tokens
    linkedin_access_token TEXT,
    linkedin_user_id VARCHAR(255),
    linkedin_connected_at TIMESTAMP NULL,
    
    -- Twitter OAuth tokens
    twitter_access_token TEXT,
    twitter_access_token_secret TEXT,
    twitter_user_id VARCHAR(255),
    twitter_connected_at TIMESTAMP NULL,
    
    INDEX idx_email (email),
    INDEX idx_linkedin_user (linkedin_user_id),
    INDEX idx_twitter_user (twitter_user_id)
);

-- Posts table to store generated and published posts
CREATE TABLE posts (
    id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    user_content TEXT NOT NULL,
    platform ENUM('twitter', 'linkedin') NOT NULL,
    generated_content TEXT,
    hashtags JSON,
    mentions JSON,
    status ENUM('pending_approval', 'approved', 'rejected', 'posted') DEFAULT 'pending_approval',
    needs_user_data BOOLEAN DEFAULT FALSE,
    regeneration_count INT DEFAULT 0,
    feedback TEXT,
    posted_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_posts (user_id),
    INDEX idx_status (status),
    INDEX idx_platform (platform),
    INDEX idx_created_at (created_at)
);

-- User data table to store personal information for content generation
CREATE TABLE user_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    data_type ENUM('skill', 'experience', 'preference', 'personal_info') NOT NULL,
    meta_data JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_data (user_id),
    INDEX idx_data_type (data_type),
    INDEX idx_created_at (created_at)
);

-- OAuth states table for secure OAuth flow
CREATE TABLE oauth_states (
    state VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    platform ENUM('twitter', 'linkedin') NOT NULL,
    oauth_data JSON,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_expires_at (expires_at),
    INDEX idx_user_platform (user_id, platform)
);

-- Scheduled posts table for post scheduling
CREATE TABLE scheduled_posts (
    id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    platform ENUM('twitter', 'linkedin') NOT NULL,
    scheduled_time TIMESTAMP NOT NULL,
    status ENUM('scheduled', 'posted', 'cancelled', 'failed') DEFAULT 'scheduled',
    task_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_scheduled (user_id),
    INDEX idx_scheduled_time (scheduled_time),
    INDEX idx_status (status)
);