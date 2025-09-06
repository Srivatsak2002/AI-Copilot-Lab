"""
Retrieval system for the Personal Knowledge Search Bot.
Handles embeddings, FAISS vector store, and RetrievalQA chain.
"""

import os
import pickle
from typing import List, Optional, Tuple
from langchain.schema import Document
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain.text_splitter import RecursiveCharacterTextSplitter
from config import Config, ModelProvider


class KnowledgeRetriever:
    """Handles document retrieval using embeddings and FAISS vector store."""
    
    def __init__(self, config: Config):
        """
        Initialize the knowledge retriever.
        
        Args:
            config: Configuration object containing model settings
        """
        self.config = config
        self.chunk_size = config.chunk_size
        self.chunk_overlap = config.chunk_overlap
        
        # Initialize embeddings and LLM based on provider
        self.embeddings = self._create_embeddings()
        self.llm = self._create_llm()
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
        )
        
        self.vectorstore: Optional[FAISS] = None
        self.qa_chain: Optional[RetrievalQA] = None
    
    def _create_embeddings(self):
        """Create embeddings instance based on provider."""
        if self.config.model_config.provider == ModelProvider.OPENAI:
            embedding_config = self.config.get_embedding_config()
            return OpenAIEmbeddings(**embedding_config)
        elif self.config.model_config.provider == ModelProvider.OLLAMA:
            embedding_config = self.config.get_embedding_config()
            return OllamaEmbeddings(**embedding_config)
        else:
            raise ValueError(f"Unsupported provider: {self.config.model_config.provider}")
    
    def _create_llm(self):
        """Create LLM instance based on provider."""
        if self.config.model_config.provider == ModelProvider.OPENAI:
            llm_config = self.config.get_llm_config()
            return ChatOpenAI(**llm_config)
        elif self.config.model_config.provider == ModelProvider.OLLAMA:
            llm_config = self.config.get_llm_config()
            return OllamaLLM(**llm_config)
        else:
            raise ValueError(f"Unsupported provider: {self.config.model_config.provider}")
    
    def create_vectorstore(self, documents: List[Document], save_path: Optional[str] = None) -> FAISS:
        """
        Create a FAISS vector store from documents.
        
        Args:
            documents: List of Document objects
            save_path: Path to save the FAISS index (uses config default if None)
            
        Returns:
            FAISS vector store
        """
        if save_path is None:
            save_path = self.config.vector_store_path
        print("🔄 Splitting documents into chunks...")
        texts = self.text_splitter.split_documents(documents)
        print(f"📄 Created {len(texts)} text chunks")
        
        print("🔄 Creating embeddings and FAISS index...")
        self.vectorstore = FAISS.from_documents(texts, self.embeddings)
        
        # Save the vector store
        self.save_vectorstore(save_path)
        print(f"💾 Vector store saved to {save_path}")
        
        return self.vectorstore
    
    def load_vectorstore(self, load_path: Optional[str] = None) -> bool:
        """
        Load an existing FAISS vector store.
        
        Args:
            load_path: Path to the FAISS index (uses config default if None)
            
        Returns:
            True if loaded successfully, False otherwise
        """
        if load_path is None:
            load_path = self.config.vector_store_path
        try:
            if os.path.exists(load_path):
                self.vectorstore = FAISS.load_local(load_path, self.embeddings, allow_dangerous_deserialization=True)
                print(f"✅ Loaded existing vector store from {load_path}")
                return True
            else:
                print(f"❌ No existing vector store found at {load_path}")
                return False
        except Exception as e:
            print(f"❌ Error loading vector store: {str(e)}")
            return False
    
    def save_vectorstore(self, save_path: Optional[str] = None):
        """
        Save the current FAISS vector store.
        
        Args:
            save_path: Path to save the FAISS index (uses config default if None)
        """
        if save_path is None:
            save_path = self.config.vector_store_path
        if self.vectorstore is not None:
            self.vectorstore.save_local(save_path)
        else:
            raise ValueError("No vector store to save")
    
    def setup_qa_chain(self, k: Optional[int] = None) -> RetrievalQA:
        """
        Set up the RetrievalQA chain.
        
        Args:
            k: Number of documents to retrieve (uses config default if None)
            
        Returns:
            RetrievalQA chain
        """
        if k is None:
            k = self.config.retrieval_k
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized. Load or create one first.")
        
        retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )
        
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True
        )
        
        print(f"🔗 QA chain set up with k={k} documents")
        return self.qa_chain
    
    def query(self, question: str) -> Tuple[str, List[Document]]:
        """
        Query the knowledge base.
        
        Args:
            question: The question to ask
            
        Returns:
            Tuple of (answer, source_documents)
        """
        if self.qa_chain is None:
            raise ValueError("QA chain not set up. Call setup_qa_chain() first.")
        
        try:
            result = self.qa_chain.invoke({"query": question})
            answer = result["result"]
            source_docs = result["source_documents"]
            
            return answer, source_docs
        except Exception as e:
            raise Exception(f"Error querying knowledge base: {str(e)}")
    
    def get_similar_documents(self, query: str, k: int = 4) -> List[Document]:
        """
        Get similar documents without using the QA chain.
        
        Args:
            query: The query string
            k: Number of documents to retrieve
            
        Returns:
            List of similar documents
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized")
        
        return self.vectorstore.similarity_search(query, k=k)
    
    def get_similar_documents_with_scores(self, query: str, k: int = 4) -> List[Tuple[Document, float]]:
        """
        Get similar documents with similarity scores.
        
        Args:
            query: The query string
            k: Number of documents to retrieve
            
        Returns:
            List of tuples (document, score)
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized")
        
        return self.vectorstore.similarity_search_with_score(query, k=k)
