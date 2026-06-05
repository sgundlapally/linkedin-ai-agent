import io
import json
import os
import urllib.request
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER


def generate_slide_content(post_text: str, api_key: str) -> list:
    prompt = f"""Take this LinkedIn post and restructure it into 6 carousel slides.

Post: {post_text}

Return ONLY a JSON array with exactly 6 slides. Each slide has:
- "title": short punchy heading (max 8 words)
- "body": 1-2 sentences max

Return ONLY the JSON array, no markdown, no backticks, no explanation."""

    payload = json.dumps({
        "model": "claude-opus-4-6",
        "max_tokens": 1000,
        "messages": [{"role": "user", "content": prompt}]
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01"
        },
        method="POST"
    )

    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        text = data["content"][0]["text"].strip()
        return json.loads(text)


def create_carousel_pdf(slides: list, author_name: str = "Saicharan Gundlapally") -> bytes:
    buffer = io.BytesIO()
    W = 7.0 * inch
    H = 7.0 * inch

    bg_colors = ["#0A66C2", "#1B1B1B", "#057642", "#0A66C2", "#1B1B1B", "#057642"]

    title_style = ParagraphStyle(
        'title',
        fontName='Helvetica-Bold',
        fontSize=28,
        textColor=colors.white,
        alignment=TA_CENTER,
        leading=36,
        spaceAfter=20
    )

    body_style = ParagraphStyle(
        'body',
        fontName='Helvetica',
        fontSize=16,
        textColor=colors.white,
        alignment=TA_CENTER,
        leading=24
    )

    author_style = ParagraphStyle(
        'author',
        fontName='Helvetica',
        fontSize=11,
        textColor=colors.white,
        alignment=TA_CENTER,
        leading=16
    )

    story = []
    for i, slide in enumerate(slides):
        story.append(Spacer(1, 1.8 * inch))
        story.append(Paragraph(slide["title"], title_style))
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph(slide["body"], body_style))
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph(f"— {author_name}", author_style))


    doc = SimpleDocTemplate(
        buffer,
        pagesize=(W, H),
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch
    )
    doc.build(story)
    return buffer.getvalue()


def publish_carousel(pdf_bytes: bytes, title: str, access_token: str, person_urn: str) -> dict:
    register_payload = json.dumps({
        "registerUploadRequest": {
            "recipes": ["urn:li:digitalmediaRecipe:feedshare-document"],
            "owner": person_urn,
            "serviceRelationships": [{
                "relationshipType": "OWNER",
                "identifier": "urn:li:userGeneratedContent"
            }]
        }
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.linkedin.com/v2/assets?action=registerUpload",
        data=register_payload,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0"
        },
        method="POST"
    )

    with urllib.request.urlopen(req) as resp:
        register_data = json.loads(resp.read().decode("utf-8"))

    upload_url = register_data["value"]["uploadMechanism"]["com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest"]["uploadUrl"]
    asset = register_data["value"]["asset"]

    upload_req = urllib.request.Request(
        upload_url,
        data=pdf_bytes,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/octet-stream"
        },
        method="PUT"
    )

    with urllib.request.urlopen(upload_req):
        pass

    post_payload = json.dumps({
        "author": person_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": title},
                "shareMediaCategory": "DOCUMENT",
                "media": [{
                    "status": "READY",
                    "media": asset,
                    "title": {"text": "Thought of the Day"}
                }]
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        }
    }).encode("utf-8")

    post_req = urllib.request.Request(
        "https://api.linkedin.com/v2/ugcPosts",
        data=post_payload,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0"
        },
        method="POST"
    )

    with urllib.request.urlopen(post_req) as resp:
        return json.loads(resp.read().decode("utf-8"))
