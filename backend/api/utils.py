import feedparser
import time
from datetime import datetime, timezone as dt_timezone
from .models import Content

def fetch_arxiv_content(query, total_results=500, batch_size=100):
    new_contents = []
    fetched = 0

    for start in range(0, total_results, batch_size):
        url = (
            f"http://export.arxiv.org/api/query?"
            f"search_query=all:{query.replace(' ', '+')}"
            f"&start={start}&max_results={batch_size}"
            f"&sortBy=submittedDate&sortOrder=descending"
        )
        feed = feedparser.parse(url)

        if not feed.entries:
            print(f"No more results at start={start}, stopping.")
            break

        for entry in feed.entries:
            title = entry.title.strip()
            summary = entry.get("summary", "").strip()
            published = datetime(*entry.published_parsed[:6], tzinfo=dt_timezone.utc)
            url_link = entry.get("link", "")
            arxiv_id = entry.get("id", "").split('/')[-1]

            if not Content.objects.filter(title=title).exists():
                content = Content.objects.create(
                    title=title,
                    description=summary,
                    created_at=published,
                    url=url_link,
                    topic=query,
                    source='arxiv',
                    arxiv_id=arxiv_id
                )
                new_contents.append(content)
                fetched += 1

        print(f"Fetched batch start={start}, total new so far: {fetched}")
        time.sleep(5)  # ← increased from 3 to 5 seconds

    return new_contents