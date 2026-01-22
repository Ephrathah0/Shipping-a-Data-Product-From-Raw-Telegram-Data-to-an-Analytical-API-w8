from telethon import TelegramClient
from telethon.tl.types import MessageMediaPhoto
from dotenv import load_dotenv
import os
import asyncio
import json
from datetime import datetime

load_dotenv()

API_ID = int(os.getenv("TELEGRAM_API_ID"))
API_HASH = os.getenv("TELEGRAM_API_HASH")
PHONE = os.getenv("TELEGRAM_PHONE")

CHANNELS = ["tikvahpharma", "lobelia4cosmetics", "chemed"]

LOG_FILE = "logs/scraper.log"
os.makedirs("logs", exist_ok=True)

async def scrape_channel(client, channel):
    today = datetime.now().strftime("%Y-%m-%d")
    json_dir = f"data/raw/telegram_messages/{today}"
    os.makedirs(json_dir, exist_ok=True)

    image_dir = f"data/raw/images/{channel}"
    os.makedirs(image_dir, exist_ok=True)

    messages = []
    msg_count = 0
    img_count = 0

    try:
        async for msg in client.iter_messages(channel, limit=50):
            record = {
                "message_id": msg.id,
                "channel_name": channel,
                "message_date": msg.date.isoformat() if msg.date else None,
                "message_text": msg.text,
                "views": msg.views,
                "forwards": msg.forwards,
                "has_media": msg.media is not None,
                "image_path": None
            }

            if isinstance(msg.media, MessageMediaPhoto):
                image_path = f"{image_dir}/{msg.id}.jpg"
                await msg.download_media(image_path)
                record["image_path"] = image_path
                img_count += 1

            messages.append(record)
            msg_count += 1

        file_path = f"{json_dir}/{channel}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)

        log_msg = f"{datetime.now()} | {channel} | Messages: {msg_count} | Images: {img_count}\n"
        with open(LOG_FILE, "a") as log:
            log.write(log_msg)

        print(f"Finished {channel}: {msg_count} messages, {img_count} images")

    except Exception as e:
        with open(LOG_FILE, "a") as log:
            log.write(f"{datetime.now()} | {channel} | ERROR: {e}\n")
        print(f"Error scraping {channel}: {e}")

async def main():
    client = TelegramClient("session", API_ID, API_HASH)
    await client.start(PHONE)

    for channel in CHANNELS:
        await scrape_channel(client, channel)

    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
