from fastapi import FastAPI
from typing import List
import json
import csv
from datetime import datetime
from api.schemas import TopProduct, ChannelActivity, MessageResult, VisualContentStats

app = FastAPI(title="Medical Telegram Analytics")

# Load data (for now, from CSV/JSON)
today = datetime.now().strftime("%Y-%m-%d")
JSON_DIR = f"data/raw/telegram_messages/{today}"
YOLO_CSV = "data/yolo/yolo_results.csv"

# Load YOLO results
yolo_data = []
with open(YOLO_CSV, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        yolo_data.append(row)

# Load messages JSON
all_messages = []
CHANNELS = ["tikvahpharma", "lobelia4cosmetics", "chemed"]
for channel in CHANNELS:
    path = f"{JSON_DIR}/{channel}.json"
    try:
        with open(path, "r", encoding="utf-8") as f:
            msgs = json.load(f)
            all_messages.extend(msgs)
    except FileNotFoundError:
        continue

# Endpoint 1: Top Products (dummy: count keywords in messages)
@app.get("/api/reports/top-products", response_model=List[TopProduct])
def top_products(limit: int = 10):
    from collections import Counter
    words = []
    for msg in all_messages:
        if msg["message_text"]:
            words.extend(msg["message_text"].split())
    counter = Counter(words)
    top = counter.most_common(limit)
    return [{"product_name": w, "mentions": c} for w, c in top]

# Endpoint 2: Channel Activity
@app.get("/api/channels/{channel_name}/activity", response_model=ChannelActivity)
def channel_activity(channel_name: str):
    posts = [m for m in all_messages if m["channel_name"] == channel_name]
    images = [m for m in posts if m.get("has_media")]
    return {
        "channel_name": channel_name,
        "total_posts": len(posts),
        "total_images": len(images)
    }

# Endpoint 3: Message Search
@app.get("/api/search/messages", response_model=List[MessageResult])
def search_messages(query: str, limit: int = 20):
    results = [m for m in all_messages if m["message_text"] and query.lower() in m["message_text"].lower()]
    return results[:limit]

# Endpoint 4: Visual Content Stats
@app.get("/api/reports/visual-content", response_model=List[VisualContentStats])
def visual_content_stats():
    stats = []
    for channel in CHANNELS:
        channel_data = [d for d in yolo_data if d["channel_name"] == channel]
        counts = {"promotional":0,"product_display":0,"lifestyle":0,"other":0}
        for d in channel_data:
            cat = d.get("image_category","other")
            counts[cat] += 1
        stats.append({"channel_name": channel, **counts})
    return stats
