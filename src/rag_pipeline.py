import os
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate


# ── Constants ─────────────────────────────────────────────────
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # Lightweight & fast embedding model
GROQ_MODEL      = "openai/gpt-oss-120b"                     # Groq hosted open-weight model
FAISS_INDEX_DIR = "faiss_index"                             # Local directory to save/load FAISS index


def load_and_split_pdf(pdf_path: str, chunk_size: int = 1000, chunk_overlap: int = 200):
    """
    Load a PDF file and split it into overlapping text chunks.

    Args:
        pdf_path: Absolute or relative path to the PDF file.
        chunk_size: Maximum number of characters per chunk.
        chunk_overlap: Number of characters shared between consecutive chunks
                       to preserve context across boundaries.

    Returns:
        Tuple of (raw documents list, split chunks list)
    """
    # Load all pages from the PDF as LangChain Document objects
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    # Split documents into smaller chunks for better retrieval accuracy
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunks = splitter.split_documents(documents)

    return documents, chunks


def build_vectorstore(chunks):
    """
    Generate embeddings for all chunks and store them in a FAISS index.

    Args:
        chunks: List of LangChain Document chunks.

    Returns:
        FAISS vectorstore object.
    """
    # Load the HuggingFace sentence-transformer embedding model locally
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    # Create FAISS index from document chunks
    vectorstore = FAISS.from_documents(chunks, embeddings)

    # Persist the index to disk so it can be reloaded without reprocessing
    vectorstore.save_local(FAISS_INDEX_DIR)

    return vectorstore


def load_vectorstore():
    """
    Load an existing FAISS index from disk.

    Returns:
        FAISS vectorstore object.
    """
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    # allow_dangerous_deserialization required by FAISS for loading local pickle files
    return FAISS.load_local(
        FAISS_INDEX_DIR,
        embeddings,
        allow_dangerous_deserialization=True
    )


def get_llm(api_key: str, temperature: float = 0.2):
    """
    Initialize the Groq LLM client.

    Args:
        api_key: Groq API key loaded from environment.
        temperature: Sampling temperature. Lower = more deterministic answers.

    Returns:
        ChatGroq LLM instance.
    """
    return ChatGroq(
        model_name=GROQ_MODEL,
        temperature=temperature,
        groq_api_key=api_key,
    )


def build_qa_chain(vectorstore, api_key: str, k: int = 3):
    """
    Build the full RAG chain: retriever + prompt + LLM.

    Args:
        vectorstore: FAISS vectorstore to retrieve context from.
        api_key: Groq API key.
        k: Number of top relevant chunks to retrieve per query.

    Returns:
        RetrievalQA chain object.
    """
    llm = get_llm(api_key)

    # Retrieve top-k most semantically similar chunks for each query
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})

    # Custom prompt — instructs the model to answer ONLY from retrieved context
    prompt_template = """You are a precise and helpful assistant.
Answer the question based ONLY on the context provided below.
If the answer is not found in the context, respond with:
"I don't know — the document does not contain this information."

Context:
{context}

Question: {question}

Answer:"""

    prompt = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"],
    )

    # "stuff" chain type: stuffs all retrieved chunks into a single prompt
    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=True,  # Return source chunks alongside the answer
    )

    return chain


def ask_question(chain, question: str) -> dict:
    """
    Run a user question through the RAG chain.

    Args:
        chain: Built RetrievalQA chain.
        question: User's question string.

    Returns:
        Dictionary with keys:
            - answer (str): Generated answer from the LLM.
            - sources (list): List of dicts with page number and snippet.
    """
    result = chain.invoke({"query": question})

    # Extract page numbers and short snippets from source documents
    sources = [
        {
            "page": doc.metadata.get("page", "?"),
            "snippet": doc.page_content[:200],
        }
        for doc in result["source_documents"]
    ]

    return {
        "answer": result["result"],
        "sources": sources,
    }
