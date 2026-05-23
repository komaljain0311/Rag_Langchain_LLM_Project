import streamlit as st
import tempfile
import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from transformers import pipeline
from langchain_community.llms import HuggingFacePipeline
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain

# Set page config for a better look
st.set_page_config(page_title="AI PDF Assistant", page_icon="🤖", layout="wide")

# Caching the LLM and Embeddings so they aren't reloaded on every interaction
@st.cache_resource
def load_llm():
    pipe = pipeline(
        "text2text-generation",
        model="google/flan-t5-small",
        max_new_tokens=200,
        device_map="auto" # use GPU if available or fallback to CPU
    )
    return HuggingFacePipeline(pipeline=pipe)

@st.cache_resource
def load_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

def process_uploaded_pdf(uploaded_file):
    # Save uploaded file to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(uploaded_file.read())
        temp_file_path = temp_file.name
    
    # Load PDF
    loader = PyPDFLoader(temp_file_path)
    documents = loader.load()
    
    # Split text
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = text_splitter.split_documents(documents)
    
    # Clean up temp file
    os.remove(temp_file_path)
    
    return chunks

def build_vectorstore(chunks, embeddings):
    return FAISS.from_documents(chunks, embeddings)

def main():
    st.title("🤖 AI PDF Assistant")
    st.markdown("Upload your PDF and ask questions! The AI will answer based on the document's content.")

    # Initialize Session State
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "vectorstore" not in st.session_state:
        st.session_state.vectorstore = None

    if "qa_chain" not in st.session_state:
        st.session_state.qa_chain = None

    # Load Models
    llm = load_llm()
    embeddings = load_embeddings()

    # Sidebar for uploading and settings
    with st.sidebar:
        st.header("📄 Document Upload")
        uploaded_file = st.file_uploader("Upload a PDF file", type=["pdf"])
        
        if uploaded_file is not None:
            if st.button("Process Document", type="primary"):
                with st.spinner("Processing PDF... This might take a moment."):
                    chunks = process_uploaded_pdf(uploaded_file)
                    st.session_state.vectorstore = build_vectorstore(chunks, embeddings)
                    
                    # Setup Memory & Chain
                    memory = ConversationBufferMemory(
                        memory_key="chat_history",
                        return_messages=True
                    )
                    
                    retriever = st.session_state.vectorstore.as_retriever(search_kwargs={"k": 3})
                    
                    st.session_state.qa_chain = ConversationalRetrievalChain.from_llm(
                        llm=llm,
                        retriever=retriever,
                        memory=memory
                    )
                st.success("Document Processed Successfully! You can now start chatting.")
        
        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.markdown("This app uses local AI models (`google/flan-t5-small` and `all-MiniLM-L6-v2`) for private document question-answering.")
        if st.button("Clear Chat History"):
            st.session_state.messages = []
            st.rerun()

    # Main Chat Area
    # Display chat messages from history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if st.session_state.qa_chain is not None:
        if prompt := st.chat_input("Ask a question about your document..."):
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
            # Add user message to state
            st.session_state.messages.append({"role": "user", "content": prompt})

            # Get AI response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        # invoke is preferred over __call__ in newer langchain versions
                        # but we'll stick to the compatible {"question": prompt} approach
                        response = st.session_state.qa_chain({"question": prompt})
                        answer = response["answer"]
                    except Exception as e:
                        answer = f"An error occurred: {str(e)}"
                
                st.markdown(answer)
            
            # Add AI message to state
            st.session_state.messages.append({"role": "assistant", "content": answer})
    else:
        st.info("👈 Please upload and process a PDF document in the sidebar to start chatting.")

if __name__ == "__main__":
    main()