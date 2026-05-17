from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document

VECTORSTORE_PATH = "vectorstore"

embeddings_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

def build_vectorstore():
    from api.models import Content
    contents = Content.objects.all()
    if not contents:
        return None
    docs = [
        Document(
            page_content=c.title + "\n" + c.description,
            metadata={"id": c.id}
        )
        for c in contents
    ]
    vectorstore = FAISS.from_documents(docs, embeddings_model)
    vectorstore.save_local(VECTORSTORE_PATH)

def load_vectorstore():
    return FAISS.load_local(
        VECTORSTORE_PATH,
        embeddings_model,
        allow_dangerous_deserialization=True
    )

def ask_question(query, conversation_history=[], k=5):
    from api.models import Content
    from api.serializers import ContentSerializer

    vectorstore = load_vectorstore()
    results = vectorstore.similarity_search(query, k=k)

    papers = []
    for doc in results:
        content_id = doc.metadata.get("id")
        try:
            content = Content.objects.get(id=content_id)
            serializer = ContentSerializer(content)
            papers.append(serializer.data)
        except Content.DoesNotExist:
            pass

    return {
        "answer": f"Here are the most relevant papers I found for '{query}':",
        "papers": papers
    }