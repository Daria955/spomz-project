from sqlalchemy import text
from app.db.session import engine


def run_security_ddl() -> None:
    statements = [
        "ALTER TABLE IF EXISTS refresh_tokens ADD COLUMN IF NOT EXISTS token_jti VARCHAR(128)",
        "ALTER TABLE IF EXISTS refresh_tokens ADD COLUMN IF NOT EXISTS expires_at TIMESTAMPTZ",
        "ALTER TABLE IF EXISTS refresh_tokens ADD COLUMN IF NOT EXISTS last_used_at TIMESTAMPTZ",
        "CREATE UNIQUE INDEX IF NOT EXISTS ix_refresh_tokens_token_jti ON refresh_tokens(token_jti)",
        "CREATE INDEX IF NOT EXISTS ix_background_jobs_celery_task_id ON background_jobs(celery_task_id)",
        "CREATE INDEX IF NOT EXISTS ix_background_jobs_created_by_user_id ON background_jobs(created_by_user_id)",
    ]
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))
        conn.execute(text("UPDATE refresh_tokens SET token_jti = COALESCE(token_jti, md5(random()::text || clock_timestamp()::text)) WHERE token_jti IS NULL"))
        conn.execute(text("UPDATE refresh_tokens SET expires_at = COALESCE(expires_at, NOW() + INTERVAL '7 days') WHERE expires_at IS NULL"))
        conn.execute(text("ALTER TABLE IF EXISTS refresh_tokens ALTER COLUMN token_jti SET NOT NULL"))
        conn.execute(text("ALTER TABLE IF EXISTS refresh_tokens ALTER COLUMN expires_at SET NOT NULL"))
