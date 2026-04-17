# 📄 RAG Document Q&A

A production-grade Retrieval Augmented Generation (RAG) application that lets you upload a PDF document and ask questions about it. Answers are generated strictly from the document content using LangChain, FAISS, and Groq.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![LangChain](https://img.shields.io/badge/LangChain-0.3.14-green)
![Streamlit](https://img.shields.io/badge/Streamlit-1.41.1-red?logo=streamlit)
![Groq](https://img.shields.io/badge/Groq-GPT--OSS--120B-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🧠 How It Works

```
PDF File
   ↓
PyPDFLoader → Load all pages
   ↓
RecursiveCharacterTextSplitter → Split into overlapping chunks
   ↓
HuggingFace Embeddings → Convert chunks to vectors
   ↓
FAISS → Store vectors locally
   ↓
User Question → Retrieve top-k relevant chunks
   ↓
Groq (GPT-OSS-120B) → Generate answer from context
   ↓
Answer + Source References ✅
```

---

## 🗂️ Project Structure

```
rag-document-qa/
├── src/
│   ├── __init__.py
│   └── rag_pipeline.py       # Core RAG logic
├── data/                     # Place your PDF files here
├── app.py                    # Streamlit application entry point
├── requirements.txt          # Python dependencies
├── environment.yml           # Conda environment definition
├── .env.example              # Environment variable template
├── .gitignore
├── README.md
├── CONTRIBUTING.md
├── CHANGELOG.md
└── LICENSE
```

---

## ⚙️ Tech Stack

| Component         | Technology                              |
|-------------------|-----------------------------------------|
| Framework         | LangChain                               |
| LLM               | Groq — openai/gpt-oss-120b              |
| Embeddings        | sentence-transformers/all-MiniLM-L6-v2  |
| Vector Store      | FAISS (local)                           |
| Document Loader   | PyPDFLoader                             |
| Frontend          | Streamlit                               |
| Environment       | Conda + Python 3.11                     |

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/rag-document-qa.git
cd rag-document-qa
```

### 2. Create and Activate Conda Environment

```bash
conda env create -f environment.yml
conda activate rag-qa
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

```bash
cp .env.example .env
```

Now open `.env` and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

> Get your free Groq API key at [console.groq.com](https://console.groq.com)

### 5. Run the Application

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 🖥️ Usage

1. Open the app in your browser
2. Enter your Groq API key in the sidebar (or set it in `.env`)
3. Upload a PDF document
4. Adjust chunk size, overlap, and top-k settings if needed
5. Click **Process Document**
6. Ask questions in the chat input
7. View answers along with source page references

---

## 🔧 Configuration Options

| Setting       | Default | Description                                      |
|---------------|---------|--------------------------------------------------|
| Chunk Size    | 1000    | Number of characters per text chunk             |
| Chunk Overlap | 200     | Overlapping characters between chunks           |
| Top K Chunks  | 3       | Number of relevant chunks retrieved per query   |

---

## 🌐 Deployment on Streamlit Cloud

1. Push your repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repository
4. Set the main file as `app.py`
5. Add `GROQ_API_KEY` in the **Secrets** section:

```toml
GROQ_API_KEY = "your_groq_api_key_here"
```

6. Click **Deploy**

---

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## 📋 Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history.

---

## 📝 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
