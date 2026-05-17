# api/tasks.py
from celery import shared_task
from .utils import fetch_arxiv_content
from .rag import build_vectorstore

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

@shared_task
def fetch_arxiv_for_all_topics(total_per_topic=500):
    """
    Fetch papers for each topic and update vectorstore.
    """
    for topic in TOPICS:
        fetch_arxiv_content(query=topic, total_results=total_per_topic, batch_size=100)
    
    # Rebuild vectorstore after fetching all papers
    build_vectorstore()