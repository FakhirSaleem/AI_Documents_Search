# Development Journey

## 1. Project Overview

This project is an AI-powered document search and question-answering system.

Its main goal is:

**"Find relevant information, even when the exact words are different."**

Users can upload documents, ask questions, and get answers based on the information in those documents.

## 2. Project Architecture

The project has three main parts:

- **Frontend:** HTML, CSS, and JavaScript provide the user interface.
- **Backend:** Flask handles user requests, document uploads, and communication with the RAG system.
- **RAG System:** Finds relevant information from documents and uses an LLM to generate answers.

## 3. Document Reading

**File:** `document_reader.py`

- Reads text from `.txt` files.
- Loads documents from the data folder.
- Prepares document text for further processing.

## 4. Document Chunking

**File:** `chunking.py`

- Divides large documents into smaller pieces called chunks.
- Uses a chunk size of 50 with an overlap of 3.
- Makes document search easier and more accurate.

## 5. Embedding Generation

**Files:** `embedding.py`, `chunks_embedding.py`

- Uses the `all-MiniLM-L6-v2` model.
- Converts text chunks into numerical vectors called embeddings.
- These embeddings help the system understand the meaning of text.

## 6. Vector Store

**File:** `vector_store.py`

- Stores document embeddings.
- Uses NumPy to save and load vectors.
- Uses document hashes to check whether documents have changed.
- Reuses existing embeddings when documents have not changed.

## 7. Semantic Search

**File:** `chunk_search.py`

- Converts the user's question into an embedding.
- Compares it with document chunk embeddings using cosine similarity.
- Finds the most relevant chunks.
- Retrieves nearby chunks when needed.

## 8. Reranking

**File:** `reranker.py`

- Uses the `cross-encoder/ms-marco-MiniLM-L-6-v2` model.
- Checks the relevance of retrieved chunks against the user's question.
- Ranks the most relevant chunks higher.

## 9. Query Rewriting

**File:** `quer_rewriter.py`

- Improves the user's question before searching.
- Uses conversation history to understand follow-up questions.
- Uses the `llama3.2:3b` model through Ollama.

## 10. Retrieval-Augmented Generation (RAG)

**File:** `rag.py`

- Connects query rewriting, semantic search, and reranking.
- Sends the best matching chunks to the LLM.
- Collects the generated answer and its sources.

## 11. Answer Generation

**File:** `llm.py`

- Uses the `llama3.2:3b` model through Ollama.
- Generates answers using the retrieved document information.
- Includes sources to show where the answer came from.

## 12. Main Initialization

**File:** `main.py`

- Connects the document processing components.
- Reads documents and creates chunks.
- Generates and stores embeddings.
- Initializes the RAG system.
- Provides a way to test the system from the terminal.

## 13. Flask Backend

**File:** `app.py`

- Runs the Flask web server.
- Connects the frontend with the RAG system.
- Handles questions and document uploads.
- Provides these routes:
  - `/` – Opens the web application.
  - `/ask` – Processes user questions.
  - `/upload` – Uploads documents.
  - `/documents` – Shows uploaded documents.

## 14. Frontend

**Files:** `index.html`, `style.css`, `script.js`

- `index.html` creates the webpage structure.
- `style.css` controls the webpage design.
- `script.js` handles user interactions and sends requests to Flask.
- Displays answers, sources, and uploaded documents.

## 15. Document Upload System

When a user uploads a document:

1. The file is saved in the data folder.
2. The RAG system is initialized again.
3. The new document is read and divided into chunks.
4. Embeddings are generated and stored.
5. The document becomes available for searching.

## 16. Complete Application Workflow

1. User opens the web application.
2. User uploads documents.
3. The system reads and processes the documents.
4. Text is divided into chunks.
5. Embeddings are generated and stored.
6. User asks a question.
7. The system rewrites the question if needed.
8. Semantic search retrieves relevant chunks.
9. Reranking selects the best chunks.
10. The LLM generates an answer.
11. The webpage displays the answer and its sources.

## 17. Current Project Files

The current application uses these 15 main files:

1. `index.html`
2. `style.css`
3. `script.js`
4. `main.py`
5. `app.py`
6. `document_reader.py`
7. `vector_store.py`
8. `chunking.py`
9. `chunks_embedding.py`
10. `embedding.py`
11. `rag.py`
12. `quer_rewriter.py`
13. `chunk_search.py`
14. `reranker.py`
15. `llm.py`

## 18. Current Status

The RAG system and Flask web application have been developed and connected.

The application can:
- Read and process text documents.
- Store document embeddings.
- Search documents by meaning.
- Retrieve and rerank relevant information.
- Generate answers using an LLM.
- Upload new documents through the web interface.
- Display answers and their sources.

**The main goal is to build a working document search system that finds useful information based on meaning, not just matching words.**