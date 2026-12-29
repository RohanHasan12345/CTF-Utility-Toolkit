-- Run once against the existing ctf_toolkit PostgreSQL database.
-- create_all() creates new tables but does not add columns to existing tables.
ALTER TABLE challenges ADD COLUMN IF NOT EXISTS machine_enabled BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE challenges ADD COLUMN IF NOT EXISTS machine_image VARCHAR(255);
ALTER TABLE challenges ADD COLUMN IF NOT EXISTS instance_ttl_minutes INTEGER NOT NULL DEFAULT 120;

CREATE TABLE IF NOT EXISTS challenge_instances (
    id VARCHAR(36) PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    challenge_id INTEGER NOT NULL REFERENCES challenges(id),
    competition_id INTEGER NOT NULL REFERENCES competitions(id),
    docker_container_id VARCHAR(128) NOT NULL UNIQUE,
    status VARCHAR(20) NOT NULL DEFAULT 'running',
    flag_hash VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    stopped_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS ix_challenge_instances_user_id ON challenge_instances(user_id);
CREATE INDEX IF NOT EXISTS ix_challenge_instances_challenge_id ON challenge_instances(challenge_id);
CREATE INDEX IF NOT EXISTS ix_challenge_instances_competition_id ON challenge_instances(competition_id);
CREATE INDEX IF NOT EXISTS ix_challenge_instances_expires_at ON challenge_instances(expires_at);
