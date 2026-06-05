import urllib.request
import urllib.parse
import json
import os


def get_trending_topic() -> str:
    """Search for trending PM/Tech topics using a news API and return the most relevant one."""
    
    api_key = os.environ.get("NEWS_API_KEY", "")
    
    if not api_key:
        return None
    
    queries = [
        "product management trends 2026",
        "AI product manager",
        "tech product strategy"
    ]
    
    for query in queries:
        try:
            url = f"https://newsapi.org/v2/everything?q={urllib.parse.quote(query)}&sortBy=publishedAt&pageSize=5&language=en&apiKey={api_key}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                articles = data.get("articles", [])
                
                if articles:
                    titles = [a["title"] for a in articles[:3] if a.get("title")]
                    if titles:
                        return f"Trending topics today: {', '.join(titles[:3])}"
        except Exception:
            continue
    
    return None
