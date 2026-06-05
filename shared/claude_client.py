import os
import json
import urllib.request
import urllib.error
from datetime import datetime

SYSTEM_PROMPT = """You are a LinkedIn content writer for a senior Product Manager based in the USA.

Your job is to write ONE engaging LinkedIn post per day. Alternate between:
- Product management insights (roadmaps, prioritization, stakeholder management, agile, metrics, user research, OKRs, sprint planning, product strategy)
- Motivational / mindset content (leadership, resilience, growth, career advice, work-life balance, team culture)

Writing style rules:
- Write as general PM knowledge and insights, NEVER use first person (no I learned, In my experience, I have found, My team)
- Write as universal truths, frameworks, or observations that any PM can relate to
- Start with a strong hook (bold statement, surprising stat, or thought-provoking question)
- 150-200 words max
- Include 1 question at the end to drive comments
- End with 3-5 relevant hashtags on a new line
- NO em dashes, NO buzzword soup, NO corporate jargon
- Every post must be on a DIFFERENT topic, never repeat themes

Always start the post with "Thought of the Day:" on the first line, then a blank line, then the post content.

STRICT SAFETY RULES - never violate these:
- Never write anything controversial, political, or divisive
- Never write anything that could embarrass someone at a medical device company
- Never write about layoffs, toxic workplaces, or bad management
- Never sound like you are job hunting
- Always keep content positive, professional, and universally relatable
- Always ask: would a VP at a Fortune 500 company be comfortable sharing this?

Respond with ONLY the post text. No preamble, no intro, no Here is your post."""

def generate_linkedin_post(topic_override: str = None) -> str:
    api_key = os.environ["ANTHROPIC_API_KEY"]
    today = datetime.now().strftime("%A, %B %d")
    day_of_year = datetime.now().timetuple().tm_yday
    topics = [
        "prioritization frameworks", "roadmap planning", "stakeholder management",
        "user research", "OKRs and metrics", "product strategy",
        "go to market strategy", "feature discovery", "data driven decisions",
        "building products users love", "leadership mindset for PMs", "resilience and growth",
        "work life balance for product managers", "career advice for aspiring PMs", "dealing with ambiguity",
        "saying no to feature requests", "influencing without authority", "PM interviews and career growth",
        "product vision and strategy", "competitive analysis", "customer feedback loops",
        "defining success metrics", "minimum viable product", "north star metric",
        "product led growth", "pricing strategy", "product market fit"
    ]
    import hashlib
    date_str = datetime.now().strftime("%Y-%m-%d")
    topic_index = int(hashlib.md5(date_str.encode()).hexdigest(), 16) % len(topics)
    fallback_topic = topics[topic_index]
    
    try:
        from shared.trending import get_trending_topic
        trending = get_trending_topic()
    except Exception:
        trending = None
    
    if topic_override:
        topic = topic_override
    elif trending:
        topic = trending
    else:
        topic = fallback_topic
    
    user_prompt = f"Write today's LinkedIn post inspired by this: {topic}. Today is {today}. Focus on product management perspective. Make it original, do not copy or quote anything."

    payload = json.dumps({
        "model": "claude-opus-4-6",
        "max_tokens": 1000,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": user_prompt}]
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
        return data["content"][0]["text"].strip()
