import os
import sys
import tempfile

import streamlit as st
from dotenv import load_dotenv

# Import the rag_pipeline module from the src package
from src.rag_pipeline import (
    load_and_split_pdf,
    build_vectorstore,
    load_vectorstore,
    build_qa_chain,
    ask_question,
    FAISS_INDEX_DIR,
)

# ── Load environment variables from .env file ─────────────────
load_dotenv()

# ── Page configuration ────────────────────────────────────────
st.set_page_config(
    page_title="RAG Document Q&A",
    page_icon="📄",
    layout="wide",
)


# ── Helper: check if FAISS index already exists on disk ───────
def index_exists() -> bool:
    return os.path.exists(FAISS_INDEX_DIR)


# ── Session state initialization ──────────────────────────────
if "qa_chain" not in st.session_state:
    st.session_state.qa_chain = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "doc_processed" not in st.session_state:
    st.session_state.doc_processed = False


# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Configuration")
    st.markdown("---")

    # API key input — read from .env or let user paste manually
    groq_api_key = st.text_input(
        label="Groq API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        help="Get your free API key at https://console.groq.com",
    )

    st.markdown("---")
    st.subheader("📂 Upload Document")

    # PDF file uploader
    uploaded_file = st.file_uploader(
        label="Upload a PDF file",
        type=["pdf"],
        help="Upload the PDF document you want to query.",
    )

    # Chunk size and overlap settings
    chunk_size = st.slider(
        label="Chunk Size",
        min_value=500,
        max_value=2000,
        value=1000,
        step=100,
        help="Number of characters per text chunk.",
    )

    chunk_overlap = st.slider(
        label="Chunk Overlap",
        min_value=0,
        max_value=500,
        value=200,
        step=50,
        help="Overlapping characters between chunks to preserve context.",
    )

    top_k = st.slider(
        label="Top K Chunks",
        min_value=1,
        max_value=10,
        value=3,
        help="Number of relevant chunks retrieved per query.",
    )

    st.markdown("---")

    # Process button — triggers PDF loading, chunking, and indexing
    process_button = st.button(
        label="🚀 Process Document",
        use_container_width=True,
        disabled=not uploaded_file or not groq_api_key,
    )

    # Load existing index button — useful if FAISS index already exists
    if index_exists():
        load_existing = st.button(
            label="📂 Load Existing Index",
            use_container_width=True,
            disabled=not groq_api_key,
        )
    else:
        load_existing = False

    # Clear chat history button
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()


# ── Process uploaded PDF ──────────────────────────────────────
if process_button and uploaded_file and groq_api_key:
    with st.spinner("Processing your document... Please wait."):
        try:
            # Save uploaded file to a temporary location on disk
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(uploaded_file.read())
                tmp_path = tmp.name

            # Load PDF and split into chunks
            documents, chunks = load_and_split_pdf(
                pdf_path=tmp_path,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
            )

            # Build FAISS vectorstore and save to disk
            vectorstore = build_vectorstore(chunks)

            # Build the full RAG QA chain
            st.session_state.qa_chain = build_qa_chain(
                vectorstore=vectorstore,
                api_key=groq_api_key,
                k=top_k,
            )

            st.session_state.doc_processed = True

            # Clean up the temporary file
            os.unlink(tmp_path)

            st.sidebar.success(
                f"✅ Document processed!\n\n"
                f"- **Pages:** {len(documents)}\n"
                f"- **Chunks:** {len(chunks)}"
            )

        except Exception as e:
            st.sidebar.error(f"❌ Error processing document: {str(e)}")


# ── Load existing FAISS index ─────────────────────────────────
if load_existing and groq_api_key:
    with st.spinner("Loading existing index..."):
        try:
            vectorstore = load_vectorstore()
            st.session_state.qa_chain = build_qa_chain(
                vectorstore=vectorstore,
                api_key=groq_api_key,
                k=top_k,
            )
            st.session_state.doc_processed = True
            st.sidebar.success("✅ Existing index loaded successfully!")

        except Exception as e:
            st.sidebar.error(f"❌ Error loading index: {str(e)}")


# ── Main UI ───────────────────────────────────────────────────
st.title("📄 RAG Document Q&A")
st.markdown(
    "Upload a PDF document, process it, and ask questions. "
    "Answers are generated strictly from the document content."
)
st.markdown("---")

# Show status banner
if not st.session_state.doc_processed:
    st.info("👈 Upload a PDF and click **Process Document** to get started.")
else:
    st.success("✅ Document ready — ask your questions below!")

# ── Chat interface ────────────────────────────────────────────

# Render existing chat history
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Show source references for assistant messages
        if message["role"] == "assistant" and "sources" in message:
            with st.expander("📚 Source References"):
                for i, source in enumerate(message["sources"], 1):
                    st.markdown(f"**Source {i} — Page {source['page']}**")
                    st.caption(source["snippet"])

# Chat input box — only active when document is processed
if st.session_state.doc_processed:
    user_input = st.chat_input("Ask a question about your document...")

    if user_input:
        # Display user message immediately
        with st.chat_message("user"):
            st.markdown(user_input)

        # Append user message to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input,
        })

        # Generate answer from RAG chain
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = ask_question(
                        chain=st.session_state.qa_chain,
                        question=user_input,
                    )

                    st.markdown(response["answer"])

                    # Show source chunks in expandable section
                    with st.expander("📚 Source References"):
                        for i, source in enumerate(response["sources"], 1):
                            st.markdown(f"**Source {i} — Page {source['page']}**")
                            st.caption(source["snippet"])

                    # Append assistant response to history
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response["answer"],
                        "sources": response["sources"],
                    })

                except Exception as e:
                    error_msg = f"❌ Error generating answer: {str(e)}"
                    st.error(error_msg)
else:
    st.chat_input("Ask a question about your document...", disabled=True)


# ── Footer ────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: grey;'>"
    "Built with LangChain · FAISS · Groq · Streamlit"
    "</div>",
    unsafe_allow_html=True,
)
