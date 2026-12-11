# AI-Powered Semantic Document Search & Question Answering System

A web-based application that allows users to upload text documents and ask questions about their content.

The system uses semantic search to find information based on meaning rather than exact word matching.

**Find relevant information, even when the exact words are different.**

## Development Journey

To learn how the project was developed step by step, see:

[View Development Journey](DEVELOPMENT.md)

## Features

- Upload multiple `.txt` documents.
- Automatically process uploaded documents.
- Search documents based on meaning.
- Ask questions using Retrieval-Augmented Generation (RAG).
- Retrieve relevant information from documents.
- Rerank search results.
- Display answers with their sources.
- Show similarity and reranking scores.
- Support follow-up questions using conversation history.
- View the list of uploaded documents.

## Technologies Used

**Backend**
- Python
- Flask

**AI and Machine Learning**
- Sentence Transformers
- Transformers
- PyTorch
- NumPy
- Scikit-learn

**Frontend**
- HTML
- CSS
- JavaScript

**AI Components**
- Text chunking
- Text embeddings
- Semantic search
- Vector similarity
- Reranking
- Query rewriting
- Retrieval-Augmented Generation (RAG)

## How It Works

```text
User uploads documents
        ↓
Documents are saved and read
        ↓
Documents are divided into chunks
        ↓
Chunks are converted into embeddings
        ↓
Embeddings are stored
        ↓
User asks a question
        ↓
Question embedding is generated
        ↓
Relevant chunks are retrieved
        ↓
Chunks are reranked
        ↓
LLM generates an answer
        ↓
Answer and sources are displayed
```

## Project Structure

```text
AI_Document_Search/
│
├── backend/
│   └── app.py
│
├── data/
│   ├── datascience.txt
│   ├── programming.txt
│   └── python.txt
│
├── src/
│   ├── document_reader.py
│   ├── chunking.py
│   ├── embedding.py
│   ├── chunks_embedding.py
│   ├── vector_store.py
│   ├── chunk_search.py
│   ├── reranker.py
│   ├── quer_rewriter.py
│   ├── rag.py
│   └── llm.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
├── main.py
├── requirements.txt
├── .gitignore
├── README.md
└── DEVELOPMENT.md
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/FakhirSaleem/AI_Documents_Search.git
cd AI_Document_Search
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Install and Run Ollama

The application uses Ollama to run the LLM locally.

Install Ollama and download the required model:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running before starting the application.

## Running the Application

Start the Flask application:

```bash
python -m backend.app
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

## Using the Application

### Upload Documents

1. Select one or more `.txt` files.
2. Click the **Upload** button.
3. The system reads and processes the documents.
4. Uploaded documents appear in the Documents List.

### Ask Questions

1. Enter a question about your uploaded documents.
2. Click the **Ask** button.
3. The system searches for relevant information.
4. The LLM generates an answer using the retrieved information.

The application displays:
- Generated answer
- Source document
- Chunk information
- Similarity score
- Reranking score
- Retrieved text

## Project Purpose

This project demonstrates how different technologies work together:

- Python Programming
- Data Structures and Algorithms
- Natural Language Processing
- Machine Learning
- Generative AI
- Semantic Search
- Retrieval-Augmented Generation
- Web Development

The main goal is to build a practical AI application that can understand questions and find relevant information from uploaded documents.