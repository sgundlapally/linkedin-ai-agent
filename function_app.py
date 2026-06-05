import azure.functions as func
import logging
import json
import os
from datetime import datetime

from shared.claude_client import generate_linkedin_post
from shared.whatsapp_client import send_whatsapp_message
from shared.state_store import save_pending_post, get_pending_post, clear_pending_post

app = func.FunctionApp()

@app.timer_trigger(
    schedule="0 0 14 * * *",
    arg_name="timer",
    run_on_startup=False
)
def post_generator(timer: func.TimerRequest) -> None:
    logging.info("Post generator triggered")
    post = generate_linkedin_post()
    post_id = save_pending_post(post)
    base_url = os.environ["FUNCTION_BASE_URL"]
    approve_url = f"{base_url}/api/approve_post?post_id={post_id}&action=approve"
    skip_url = f"{base_url}/api/approve_post?post_id={post_id}&action=skip"
    edit_url = f"{base_url}/api/approve_post?post_id={post_id}&action=edit"
    regenerate_url = f"{base_url}/api/approve_post?post_id={post_id}&action=regenerate"
    message = (
        f"LinkedIn Post Draft - {datetime.now().strftime('%b %d')}\n\n"
        f"{post[:600]}\n\n"
        f"---\n"
        f"Approve: {approve_url}\n"
        f"Edit: {edit_url}\n"
        f"Regenerate: {regenerate_url}\n"
        f"Skip: {skip_url}"
    )
    send_whatsapp_message(message)
    logging.info("Post draft sent via WhatsApp")

@app.route(route="approve_post", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def approve_post(req: func.HttpRequest) -> func.HttpResponse:
    post_id = req.params.get("post_id")
    action = req.params.get("action")
    edit_text = req.params.get("text")
    if not post_id or not action:
        return func.HttpResponse("Missing post_id or action", status_code=400)
    post = get_pending_post(post_id)
    if not post:
        return func.HttpResponse("Post not found or already actioned.", status_code=404)
    if action == "confirm":
        from shared.linkedin_client import publish_post
        publish_post(post)
        clear_pending_post(post_id)
        send_whatsapp_message("Post published to LinkedIn!")
        return func.HttpResponse("<html><body style='font-family:sans-serif;text-align:center;padding:40px'><h2>Post published to LinkedIn!</h2><p>Check your LinkedIn profile.</p></body></html>", mimetype="text/html", status_code=200)

    if action == "approve":
        base_url = os.environ["FUNCTION_BASE_URL"]
        confirm_url = f"{base_url}/api/approve_post?post_id={post_id}&action=confirm"
        html = f"""<html><body style='font-family:sans-serif;max-width:600px;margin:40px auto;padding:20px;text-align:center'>
        <h2>Ready to post to LinkedIn?</h2>
        <p style='font-size:14px;color:#666;margin:20px 0'>{post[:300]}...</p>
        <a href='{confirm_url}' style='display:inline-block;padding:14px 28px;background:#0077b5;color:white;text-decoration:none;border-radius:6px;font-size:16px;margin-top:10px'>
        Yes, publish this post
        </a>
        </body></html>"""
        return func.HttpResponse(html, mimetype="text/html", status_code=200)

    if action == "approve_old":
        try:
            from shared.carousel import generate_slide_content, create_carousel_pdf, publish_carousel
            api_key = os.environ["ANTHROPIC_API_KEY"]
            access_token = os.environ["LINKEDIN_ACCESS_TOKEN"]
            person_urn = os.environ["LINKEDIN_PERSON_URN"]
            slides = generate_slide_content(post, api_key)
            pdf_bytes = create_carousel_pdf(slides, "Saicharan Gundlapally")
            publish_carousel(pdf_bytes, post[:200], access_token, person_urn)
            clear_pending_post(post_id)
            send_whatsapp_message("Carousel published to LinkedIn!")
            return func.HttpResponse("Carousel published!", status_code=200)
        except Exception as e:
            logging.error(f"Carousel failed, falling back to text post: {e}")
            from shared.linkedin_client import publish_post
            publish_post(post)
            clear_pending_post(post_id)
            send_whatsapp_message("Post published to LinkedIn!")
            return func.HttpResponse("Post published!", status_code=200)
    elif action == "skip":
        clear_pending_post(post_id)
        send_whatsapp_message("Post skipped for today.")
        return func.HttpResponse("Post skipped.", status_code=200)
    elif action == "edit":
        if edit_text:
            from shared.linkedin_client import publish_post
            publish_post(edit_text)
            clear_pending_post(post_id)
            send_whatsapp_message(f"Edited post published!")
            return func.HttpResponse("Edited post published!", status_code=200)
        else:
            base_url = os.environ["FUNCTION_BASE_URL"]
            html = f"""<html><body style="font-family:sans-serif;max-width:600px;margin:40px auto;padding:20px">
            <h2>Edit your post</h2>
            <form method="GET" action="{base_url}/api/approve_post">
              <input type="hidden" name="post_id" value="{post_id}">
              <input type="hidden" name="action" value="edit">
              <textarea name="text" rows="10" style="width:100%;font-size:15px;padding:10px">{post}</textarea><br><br>
              <button type="submit" style="padding:10px 24px;background:#0077b5;color:white;border:none;border-radius:6px;font-size:15px;cursor:pointer">Publish</button>
            </form></body></html>"""
            return func.HttpResponse(html, mimetype="text/html", status_code=200)
    elif action == "regenerate":
        clear_pending_post(post_id)
        import time
        time.sleep(1)
        new_post = generate_linkedin_post(topic_override="Pick a completely different topic than usual. Be creative and unexpected.")
        new_post_id = save_pending_post(new_post)
        base_url = os.environ["FUNCTION_BASE_URL"]
        approve_url = f"{base_url}/api/approve_post?post_id={new_post_id}&action=approve"
        skip_url = f"{base_url}/api/approve_post?post_id={new_post_id}&action=skip"
        edit_url = f"{base_url}/api/approve_post?post_id={new_post_id}&action=edit"
        regenerate_url = f"{base_url}/api/approve_post?post_id={new_post_id}&action=regenerate"
        message = (
            f"New Post Draft\n\n"
            f"{new_post[:600]}\n\n"
            f"---\n"
            f"Approve: {approve_url}\n"
            f"Edit: {edit_url}\n"
            f"Regenerate: {regenerate_url}\n"
            f"Skip: {skip_url}"
        )
        send_whatsapp_message(message)
        return func.HttpResponse("New post generated and sent to WhatsApp!", status_code=200)

    return func.HttpResponse("Unknown action", status_code=400)

@app.timer_trigger(
    schedule="0 0 3 * * *",
    arg_name="timer_report",
    run_on_startup=False
)
def daily_report(timer_report: func.TimerRequest) -> None:
    logging.info("Daily report triggered")
    from shared.state_store import get_daily_stats
    stats = get_daily_stats()
    report = (
        f"LinkedIn Daily Report - {datetime.now().strftime('%b %d')}\n\n"
        f"Posts: {stats.get('posts_published', 0)} published, {stats.get('posts_skipped', 0)} skipped\n"
        f"Messages: {stats.get('messages_auto_replied', 0)} auto-replied, {stats.get('messages_flagged', 0)} flagged\n"
        f"Engagements: {stats.get('likes_sent', 0)} likes, {stats.get('comments_sent', 0)} comments\n"
        f"Profile views: {stats.get('profile_views', 'n/a')}\n\n"
        f"Next post draft arrives at 8am tomorrow."
    )
    send_whatsapp_message(report)
