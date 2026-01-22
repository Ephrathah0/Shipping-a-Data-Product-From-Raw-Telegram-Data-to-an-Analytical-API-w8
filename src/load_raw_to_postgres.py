import os
import json
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# Table creation (if not exists)
with engine.connect() as conn:
    conn.execute(text("""
        CREATE SCHEMA IF NOT EXISTS raw;
        CREATE TABLE IF NOT EXISTS raw.telegram_messages (
            message_id BIGINT PRIMARY KEY,
            channel_name TEXT,
            message_date TIMESTAMP,
            message_text TEXT,
            views INT,
            forwards INT,
            has_media BOOLEAN,
            image_path TEXT
        );
    """))

# Load JSON (example: tikvahpharma)
json_path = "data/raw/telegram_messages/2026-01-22/tikvahpharma.json"

with open(json_path, "r", encoding="utf-8") as f:
    messages = json.load(f)

with engine.begin() as conn:
    for msg in messages:
        conn.execute(
            text("""
            INSERT INTO raw.telegram_messages
            (message_id, channel_name, message_date, message_text, views, forwards, has_media, image_path)
            VALUES (:message_id, :channel_name, :message_date, :message_text, :views, :forwards, :has_media, :image_path)
            ON CONFLICT (message_id) DO NOTHING;
            """),
            **msg
        )

print("Loaded messages into PostgreSQL ✅")
