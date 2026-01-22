import os
import csv
from ultralytics import YOLO
import json
from datetime import datetime

# Load JSON to know which images to process
today = datetime.now().strftime("%Y-%m-%d")
CHANNELS = ["tikvahpharma", "lobelia4cosmetics", "chemed"]
JSON_DIR = f"data/raw/telegram_messages/{today}"
IMAGE_DIR = "data/raw/images"

# Initialize YOLO model
model = YOLO("yolov8n.pt")  # nano model

# Output CSV
os.makedirs("data/yolo", exist_ok=True)
csv_file = "data/yolo/yolo_results.csv"

with open(csv_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "message_id", "channel_name", "image_path", "detected_class",
        "confidence_score", "image_category"
    ])
    writer.writeheader()

    for channel in CHANNELS:
        json_path = f"{JSON_DIR}/{channel}.json"
        if not os.path.exists(json_path):
            print(f"JSON not found: {json_path}")
            continue

        with open(json_path, "r", encoding="utf-8") as jf:
            messages = json.load(jf)

        for msg in messages:
            image_path = msg.get("image_path")
            if image_path and os.path.exists(image_path):
                results = model(image_path)

                # If multiple objects detected, take top 1 by confidence
                if results[0].boxes:
                    box = results[0].boxes[0]
                    detected_class = model.names[int(box.cls[0])]
                    confidence_score = float(box.conf[0])
                else:
                    detected_class = "none"
                    confidence_score = 0.0

                # Classify image
                # Simple heuristic based on YOLO class names
                if "person" in detected_class and detected_class != "none":
                    if "bottle" in detected_class or "cell phone" in detected_class:
                        image_category = "promotional"
                    else:
                        image_category = "lifestyle"
                elif "bottle" in detected_class or "cell phone" in detected_class:
                    image_category = "product_display"
                else:
                    image_category = "other"

                writer.writerow({
                    "message_id": msg["message_id"],
                    "channel_name": channel,
                    "image_path": image_path,
                    "detected_class": detected_class,
                    "confidence_score": confidence_score,
                    "image_category": image_category
                })
            else:
                # No image to process
                continue

print(f"YOLO detection complete. Results saved to {csv_file}")
