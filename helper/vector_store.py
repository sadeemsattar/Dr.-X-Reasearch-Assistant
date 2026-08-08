import os
import psutil
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Qdrant

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text:latest")


class Vectorstore:

    def get_vectorstore(self, chunks, model_name=EMBEDDING_MODEL):
        if not chunks:
            return None
        embeddings = OllamaEmbeddings(
            model=model_name,
            num_thread=max(1, int(psutil.cpu_count() * 0.9)),
        )

        vectorstore = Qdrant.from_documents(
            documents=chunks,
            embedding=embeddings,
            collection_name="document_hub",
            location=":memory:",
        )
        return vectorstore
