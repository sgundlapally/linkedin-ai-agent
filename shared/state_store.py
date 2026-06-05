import os
import json
import uuid
import logging
from datetime import datetime, date
from azure.storage.blob import BlobServiceClient

def _get_blob_client(blob_name: str):
    conn_str = os.environ["AZURE_STORAGE_CONNECTION_STRING"]
    container = os.environ.get("STORAGE_CONTAINER", "linkedin-agent")
    service = BlobServiceClient.from_connection_string(conn_str)
    return service.get_blob_client(container=container, blob=blob_name)

def save_pending_post(post_text: str) -> str:
    post_id = str(uuid.uuid4())[:8]
    blob = _get_blob_client(f"pending_posts/{post_id}.json")
    blob.upload_blob(
        json.dumps({"post_id": post_id, "text": post_text, "created": str(datetime.utcnow())}),
        overwrite=True
    )
    return post_id

def get_pending_post(post_id: str):
    try:
        blob = _get_blob_client(f"pending_posts/{post_id}.json")
        data = json.loads(blob.download_blob().readall())
        from datetime import timezone
        created = datetime.fromisoformat(data["created"])
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        age = (datetime.now(timezone.utc) - created).total_seconds()
        if age > 86400:
            blob.delete_blob()
            return None
        return data["text"]
    except Exception:
        return None

def clear_pending_post(post_id: str) -> None:
    try:
        blob = _get_blob_client(f"pending_posts/{post_id}.json")
        blob.delete_blob()
    except Exception as e:
        logging.warning(f"Could not delete pending post {post_id}: {e}")

def _stats_key() -> str:
    return f"stats/{date.today().isoformat()}.json"

def _load_stats() -> dict:
    try:
        blob = _get_blob_client(_stats_key())
        return json.loads(blob.download_blob().readall())
    except Exception:
        return {"posts_published": 0, "posts_skipped": 0, "messages_auto_replied": 0, "messages_flagged": 0, "likes_sent": 0, "comments_sent": 0, "profile_views": "n/a"}

def _save_stats(stats: dict) -> None:
    blob = _get_blob_client(_stats_key())
    blob.upload_blob(json.dumps(stats), overwrite=True)

def increment_stat(key: str, by: int = 1) -> None:
    stats = _load_stats()
    stats[key] = stats.get(key, 0) + by
    _save_stats(stats)

def get_daily_stats() -> dict:
    return _load_stats()
