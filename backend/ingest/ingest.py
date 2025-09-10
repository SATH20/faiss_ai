import os
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.document_loaders import DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter


loader = DirectoryLoader(
    '../docs',
    glob='**/*.md',
    show_progress=True
)

documents = loader.load()

# 2. Split into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

texts = text_splitter.split_documents(documents)

# 3. Generate Embeddings
embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# 4. Create Vector DB and Save
vectorstore = FAISS.from_documents(texts, embedding_model)

vectorstore.save_local("faiss_index")

print("✅ Ingestion complete. Vector store saved to faiss_index/")
