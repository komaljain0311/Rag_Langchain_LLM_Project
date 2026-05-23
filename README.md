# Komo AI - Intelligent Voice Assistant (RAG Pipeline)

Komo AI is a full-stack, AI-powered web application that allows users to upload PDF documents and interact with them using natural language. It utilizes a robust Retrieval-Augmented Generation (RAG) architecture, backed by a FastAPI server and a sleek glassmorphism-styled frontend.

## 🚀 Key Features

*   **RAG Architecture:** Intelligently answers questions based *only* on the context of the uploaded PDF documents.
*   **Voice Integration:** Supports Web Speech API for both dictation (speech-to-text) and reading answers aloud (text-to-speech) using native high-quality Neural voices.
*   **Secure Authentication:** User registration and login system with password hashing (Bcrypt) and session tracking (SQLite).
*   **Vector Search:** Uses FAISS and `sentence-transformers/all-MiniLM-L6-v2` to efficiently chunk and index large PDF files.
*   **Lightweight LLM:** Powered by `google/flan-t5-small` locally to ensure fast responses without requiring expensive API keys.
*   **Modern UI/UX:** A futuristic dark-themed interface with neon accents and responsive glassmorphism design.

## 🛠️ Technology Stack

*   **Backend:** Python, FastAPI, Uvicorn
*   **AI/ML:** LangChain, HuggingFace Transformers, FAISS
*   **Database:** SQLite, SQLAlchemy
*   **Frontend:** HTML5, CSS3 (Vanilla), JavaScript, FontAwesome
*   **Security:** Passlib (Bcrypt)

## ⚙️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/komaljain0311/Rag_Langchain_LLM_Project.git
   cd Rag_Langchain_LLM_Project
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

3. **Install dependencies:**
   *(Ensure you have PyTorch installed for your specific OS/Compute architecture)*
   ```bash
   pip install fastapi uvicorn sqlalchemy passlib bcrypt langchain langchain_community sentence-transformers transformers faiss-cpu pypdf
   ```

4. **Run the Application:**
   ```bash
   uvicorn main:app --reload
   ```

5. **Access the Web Interface:**
   Open your browser and navigate to `http://localhost:8000/`.

## 🎤 How to Use
1. Register for a new account on the landing page and log in.
2. Click **Choose PDF** in the sidebar to upload a document.
3. Once processed, type a question in the chat box or click the **Microphone** icon to speak your query.
4. Komo AI will search your document and provide an accurate answer.
5. Ensure **Auto-Read** is enabled if you want the AI to read the response out loud.

## 📝 License
This project is created for educational and demonstration purposes.
