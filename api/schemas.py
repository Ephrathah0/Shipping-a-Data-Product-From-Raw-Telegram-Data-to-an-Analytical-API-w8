from pydantic import BaseModel
from typing import Optional

class TopProduct(BaseModel):
    product_name: str
    mentions: int

class ChannelActivity(BaseModel):
    channel_name: str
    total_posts: int
    total_images: int

class MessageResult(BaseModel):
    message_id: int
    channel_name: str
    message_text: str
    views: Optional[int]
    forwards: Optional[int]

class VisualContentStats(BaseModel):
    channel_name: str
    promotional: int
    product_display: int
    lifestyle: int
    other: int
