import django
import os
import sys
os.environ.setdefault('DJANGO_SETTINGS_METHOD', 'backend.settings')
django.setup()

from api.utils import fetch_arxiv_content
from api.models import Content

topic = " ".join(sys.argv[1:])
if not topic:
    print("Usage: python fetch_topic.py Computer Vision")
    sys.exit(1)

print(f"\n--- Fetching: {topic} ---")
results = fetch_arxiv_content(topic, total_results=200, batch_size=100)
print(f"✅ Done! New papers: {len(results)}")
print(f"Total in DB: {Content.objects.count()}")