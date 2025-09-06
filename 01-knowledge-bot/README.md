# Personal Knowledge Search Bot

A powerful Python application that lets you load documents (PDFs, with extensibility for Notion/Google Docs) and ask questions about them using AI. Built with LangChain, OpenAI embeddings, and FAISS vector store.

## 🚀 Features

- **Document Loading**: Load PDF and text documents into your knowledge base
- **Intelligent Search**: Ask questions and get answers based on your documents
- **Source Attribution**: See exactly which document chunks were used for each answer
- **Persistent Storage**: FAISS index is saved locally, so you don't rebuild every time
- **Multiple Model Support**: Use OpenAI API or local models (Ollama)
- **Configurable**: Easy configuration via environment variables
- **Extensible Design**: Easy to add support for Notion, Google Docs, and other sources
- **Interactive CLI**: Simple command-line interface for easy use

## 📁 Project Structure

```
01-knowledge-bot/
├── src/
│   ├── __init__.py
│   ├── knowledge_bot.py    # Main CLI application
│   ├── loaders.py          # Document loading (PDF, TXT, future: Notion/Docs)
│   ├── retriever.py        # Embeddings, FAISS, and RetrievalQA chain
│   └── config.py           # Configuration management
├── data/
│   └── sample.pdf          # Your documents go here
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🛠️ Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- Either:
  - OpenAI API key, OR
  - Ollama installed locally with models

### 2. Create Virtual Environment

```bash
cd 01-knowledge-bot
python -m venv venv  #or python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Model Provider

Choose between OpenAI API or local Ollama models:

#### Option A: OpenAI API (Default)
```bash
export OPENAI_API_KEY="your-openai-api-key-here"
export MODEL_PROVIDER="openai"  # Optional, this is the default
```

#### Option B: Local Ollama Models
```bash
export MODEL_PROVIDER="ollama"
export OLLAMA_BASE_URL="http://localhost:11434"  # Default Ollama URL
export OLLAMA_MODEL="llama2"  # Your preferred model
export OLLAMA_EMBEDDING_MODEL="nomic-embed-text"  # Embedding model
```

Or create a `.env` file in the project root:
```
# For OpenAI
MODEL_PROVIDER=openai
OPENAI_API_KEY=your-openai-api-key-here

# For Ollama
MODEL_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
```

### 5. Add Your Documents

Place your PDF or text files in the `data/` directory:
```bash
cp your-document.pdf data/
cp your-notes.txt data/
```

### 6. Ollama Setup (If Using Local Models)

If you chose Ollama as your model provider:

1. **Install Ollama**: Visit [ollama.ai](https://ollama.ai) and install Ollama
2. **Pull required models**:
   ```bash
   # Pull a language model (choose one)
   ollama pull llama2
   # or
   ollama pull mistral
   # or
   ollama pull codellama
   
   # Pull an embedding model
   ollama pull nomic-embed-text
   ```
3. **Start Ollama service**:
   ```bash
   ollama serve
   ```

## 🚀 Quick Start Guide

### For Local Ollama Users (Recommended)

If you have Ollama running locally, follow these steps:

#### Step 1: Set Up Environment Variables
```bash
# Set model provider to Ollama
export MODEL_PROVIDER="ollama"

# Configure Ollama connection
export OLLAMA_BASE_URL="http://localhost:11434"
export OLLAMA_MODEL="gemma3:270m"  # or your preferred model
export OLLAMA_EMBEDDING_MODEL="nomic-embed-text"
```

#### Step 2: Create Virtual Environment
```bash
cd 01-knowledge-bot
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 4: Pull Required Ollama Models
```bash
# Pull embedding model (required)
ollama pull nomic-embed-text

# Pull language model (if not already installed)
ollama pull gemma3:270m  # or your preferred model
```

#### Step 5: Start Ollama Service
```bash
ollama serve
```

#### Step 6: Run the Knowledge Bot
```bash
python src/knowledge_bot.py
```

The bot will:
1. Load all PDFs and text files from the `data/` directory
2. Create embeddings using your local `nomic-embed-text` model
3. Build a FAISS index (first time only, then reuses it)
4. Start an interactive Q&A session using your local LLM

#### First-Time Setup Output
On your first run, you'll see:
```
🔧 Current Configuration:
   Provider: ollama
   Model: gemma3:270m
   Embedding Model: nomic-embed-text
   Base URL: http://localhost:11434
   Vector Store: faiss_index
   Data Directory: data
   Chunk Size: 1000
   Retrieval K: 4

🚀 Starting Personal Knowledge Search Bot...
❌ No existing vector store found at faiss_index
📁 Loading documents from data...
✅ Loaded 1 text chunks from sample.txt
📚 Total documents loaded: 1
🔄 Splitting documents into chunks...
📄 Created 4 text chunks
🔄 Creating embeddings and FAISS index...
💾 Vector store saved to faiss_index
✅ Knowledge base created successfully
🔗 QA chain set up with k=4 documents
```

#### Subsequent Runs
On subsequent runs, it will be faster:
```
✅ Loaded existing vector store from faiss_index
✅ Using existing knowledge base
🔗 QA chain set up with k=4 documents
```

### For OpenAI API Users

#### Step 1: Set Up Environment Variables
```bash
export MODEL_PROVIDER="openai"  # or leave unset (default)
export OPENAI_API_KEY="your-openai-api-key-here"
```

#### Step 2-3: Same as Ollama (create venv and install dependencies)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Step 4: Run the Knowledge Bot
```bash
python src/knowledge_bot.py
```

## 🎯 Usage

### Basic Usage

Run the knowledge bot:
```bash
python src/knowledge_bot.py
```

The bot will:
1. Load all PDFs and text files from the `data/` directory
2. Create embeddings and build a FAISS index (first time only)
3. Start an interactive Q&A session

### Interactive Commands

Once running, you can:

- **Ask questions**: Type any question about your documents
- **View sources**: Type `sources` to see loaded documents
- **View config**: Type `config` to see current configuration
- **Get help**: Type `help` for available commands
- **Exit**: Type `exit` or press Ctrl+C

### Example Session

```
🔧 Current Configuration:
   Provider: ollama
   Model: gemma3:270m
   Embedding Model: nomic-embed-text
   Base URL: http://localhost:11434
   Vector Store: faiss_index
   Data Directory: data
   Chunk Size: 1000
   Retrieval K: 4

🚀 Starting Personal Knowledge Search Bot...
✅ Loaded existing vector store from faiss_index
✅ Using existing knowledge base
🔗 QA chain set up with k=4 documents

🤖 Personal Knowledge Search Bot
==================================================
Ask me anything about your documents!
Type 'exit' to quit, 'help' for more options
──────────────────────────────────────────────────

❓ Your question: What is machine learning?

🔍 Searching knowledge base...

💡 Answer:
──────────────────────────────
Machine learning is a subset of artificial intelligence that enables computers to learn and make decisions from data without being explicitly programmed for every task.

📚 Sources:
──────────────────────────────────────────────────
1. 📄 sample.txt (Page Unknown)
   Machine learning is a subset of artificial intelligence that focuses on algorithms and statistical models that enable computer systems to improve their performance on a specific task through experience...

❓ Your question: exit
👋 Goodbye!
```

## 🔧 Advanced Usage

### Environment Variables Reference

#### Ollama Configuration
```bash
export MODEL_PROVIDER="ollama"                    # Use Ollama instead of OpenAI
export OLLAMA_BASE_URL="http://localhost:11434"   # Ollama server URL
export OLLAMA_MODEL="gemma3:270m"                 # Language model name
export OLLAMA_EMBEDDING_MODEL="nomic-embed-text"  # Embedding model name
export OLLAMA_TEMPERATURE="0.1"                   # Model temperature (optional)
```

#### OpenAI Configuration
```bash
export MODEL_PROVIDER="openai"                    # Use OpenAI (default)
export OPENAI_API_KEY="your-api-key-here"         # Your OpenAI API key
export OPENAI_MODEL="gpt-3.5-turbo"               # Language model name
export OPENAI_EMBEDDING_MODEL="text-embedding-ada-002"  # Embedding model
export OPENAI_TEMPERATURE="0.1"                   # Model temperature (optional)
```

#### General Configuration
```bash
export DATA_DIR="data"                            # Documents directory
export VECTOR_STORE_PATH="faiss_index"            # Vector store path
```

### Custom Data Directory

Specify a different directory for your documents:
```bash
python src/knowledge_bot.py /path/to/your/documents
```

### Programmatic Usage

You can also use the components programmatically:

```python
from src.loaders import DocumentLoader
from src.retriever import KnowledgeRetriever

# Load documents
loader = DocumentLoader()
documents = loader.load_documents_from_directory("data/")

# Set up retriever
retriever = KnowledgeRetriever(openai_api_key="your-key")
retriever.create_vectorstore(documents)
retriever.setup_qa_chain()

# Query
answer, sources = retriever.query("Your question here")
print(answer)
```

## 🏗️ Architecture

### Components

1. **DocumentLoader** (`loaders.py`): Handles loading PDFs and other document types
2. **KnowledgeRetriever** (`retriever.py`): Manages embeddings, FAISS vector store, and QA chain
3. **KnowledgeBot** (`knowledge_bot.py`): Main CLI application that orchestrates everything

### Key Features

- **Text Chunking**: Documents are split into manageable chunks (1000 chars, 200 overlap)
- **Embeddings**: Uses OpenAI's `text-embedding-ada-002` for vector representations
- **Vector Store**: FAISS for fast similarity search
- **Retrieval**: Retrieves top 4 most relevant chunks for each query
- **LLM**: Uses GPT-3.5-turbo for generating answers

## 🔮 Future Extensions

The project is designed to be easily extensible:

### Adding Notion Support
```python
# In loaders.py
from langchain_community.document_loaders import NotionDBLoader

class NotionLoader:
    def load_notion_database(self, database_id: str):
        # Implementation here
        pass
```

### Adding Google Docs Support
```python
# In loaders.py
from langchain_community.document_loaders import GoogleDriveLoader

class GoogleDocsLoader:
    def load_google_docs(self, folder_id: str):
        # Implementation here
        pass
```

### Adding More Vector Stores
```python
# In retriever.py
from langchain_community.vectorstores import Chroma, Pinecone

# Easy to switch between vector stores
```

## 🐛 Troubleshooting

### Common Issues

1. **"OPENAI_API_KEY not set" or "MODEL_PROVIDER configuration error"**
   - Make sure you've set the environment variables or created a `.env` file
   - For OpenAI: Set `OPENAI_API_KEY`
   - For Ollama: Set `MODEL_PROVIDER=ollama` and ensure Ollama is running

2. **"No documents found"**
   - Ensure you have PDF or text files in the `data/` directory

3. **"Error loading PDF"**
   - Check that your PDF files are not corrupted or password-protected

4. **"Connection refused" (Ollama)**
   - Make sure Ollama is running: `ollama serve`
   - Check that the model is pulled: `ollama list`
   - Verify the base URL in your configuration

5. **"LangChainDeprecationWarning" for Ollama**
   - Install the latest Ollama package: `pip install langchain-ollama`
   - This fixes the deprecation warnings for OllamaEmbeddings and OllamaLLM

6. **"name 'chunk_size' is not defined" error**
   - This is fixed in the latest version of the code
   - Make sure you're using the updated `retriever.py` file

7. **Import errors**
   - Make sure you've installed all dependencies: `pip install -r requirements.txt`
   - Install the Ollama package: `pip install langchain-ollama`

### Performance Tips

- The first run will be slower as it creates embeddings
- Subsequent runs will be faster as the FAISS index is reused
- For large documents, consider increasing chunk size in `retriever.py`

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve the bot!

---

**Happy Knowledge Searching! 🧠✨**
