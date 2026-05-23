import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from transformers import pipeline
from langchain_community.llms import HuggingFacePipeline
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
from langchain.llms.base import LLM
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from typing import Any, Optional, List

# Global instances to avoid reloading
_llm = None
_embeddings = None
vectorstore = None
qa_chain = None
memory = None

class FlanT5LLM(LLM):
    tokenizer: Any = None
    model: Any = None
    
    class Config:
        arbitrary_types_allowed = True

    @property
    def _llm_type(self) -> str:
        return "flan-t5"
        
    def _call(self, prompt: str, stop: Optional[List[str]] = None, **kwargs: Any) -> str:
        inputs = self.tokenizer(prompt, return_tensors="pt")
        outputs = self.model.generate(**inputs, max_new_tokens=200)
        return self.tokenizer.decode(outputs[0], skip_special_tokens=True)

def load_llm():
    global _llm
    if _llm is None:
        _llm = FlanT5LLM(
            tokenizer=AutoTokenizer.from_pretrained("google/flan-t5-small"),
            model=AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-small")
        )
    return _llm

def load_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
    return _embeddings

def process_pdf(file_path: str):
    global vectorstore, qa_chain, memory
    
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = text_splitter.split_documents(documents)
    
    embeddings = load_embeddings()
    vectorstore = FAISS.from_documents(chunks, embeddings)
    
    llm = load_llm()
    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    
    qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        memory=memory
    )
    return len(chunks)

def ask_question(query: str) -> str:
    global qa_chain
    if qa_chain is None:
        return "Please upload a PDF document first."
    
    greetings = ["hi", "hello", "hey", "hi there", "hello there", "good morning", "good afternoon", "good evening"]
    clean_query = query.strip().lower().rstrip('.!?,')
    if clean_query in greetings:
        return "Hello! I am Komo AI. I have loaded your document. Please ask me any questions related to the PDF!"
    
    try:
        response = qa_chain.invoke({"question": query})
        return response["answer"]
    except Exception as e:
        return f"Error: {str(e)}"
