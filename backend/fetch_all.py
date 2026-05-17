import django
import os
import time 
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.utils import fetch_arxiv_content
from api.models import Content

TOPICS = [
    "Artificial Intelligence",
    "Machine Learning",
    "Computer Vision",
    "Natural Language Processing",
    "Robotics",
    "Deep Learning",
    "Reinforcement Learning",
    "Quantum Computing",
    "Bioinformatics",
    "Cybersecurity"
]

total_new = 0
for topic in TOPICS:
    print(f"\n--- Fetching: {topic} ---")
    results = fetch_arxiv_content(topic, total_results=500, batch_size=100)
    total_new += len(results)
    print(f"New papers for '{topic}': {len(results)}")
    print("Waiting 15 seconds before next topic...")
    time.sleep(15)  # ← pause between topics

print(f"\n✅ Done! Total new papers fetched: {total_new}")
print(f"Total papers in DB: {Content.objects.count()}")

from api.rag import build_vectorstore
print("\nBuilding vectorstore...")
build_vectorstore()
print("✅ Vectorstore built!")