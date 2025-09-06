"""
Document loaders for the Personal Knowledge Search Bot.
Currently supports PDF files, designed to be extensible for Notion/Google Docs.
"""

import os
from typing import List, Optional
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.schema import Document


class DocumentLoader:
    """Handles loading documents from various sources."""
    
    def __init__(self):
        self.supported_extensions = {'.pdf', '.txt'}
    
    def load_pdf(self, file_path: str) -> List[Document]:
        """
        Load a PDF file and return a list of Document objects.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            List of Document objects
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file is not a PDF
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not file_path.lower().endswith('.pdf'):
            raise ValueError(f"File must be a PDF: {file_path}")
        
        try:
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            print(f"✅ Loaded {len(documents)} pages from {os.path.basename(file_path)}")
            return documents
        except Exception as e:
            raise Exception(f"Error loading PDF {file_path}: {str(e)}")
    
    def load_text(self, file_path: str) -> List[Document]:
        """
        Load a text file and return a list of Document objects.
        
        Args:
            file_path: Path to the text file
            
        Returns:
            List of Document objects
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file is not a text file
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not file_path.lower().endswith('.txt'):
            raise ValueError(f"File must be a text file: {file_path}")
        
        try:
            loader = TextLoader(file_path, encoding='utf-8')
            documents = loader.load()
            print(f"✅ Loaded {len(documents)} text chunks from {os.path.basename(file_path)}")
            return documents
        except Exception as e:
            raise Exception(f"Error loading text file {file_path}: {str(e)}")
    
    def load_documents_from_directory(self, directory_path: str) -> List[Document]:
        """
        Load all supported documents from a directory.
        
        Args:
            directory_path: Path to the directory containing documents
            
        Returns:
            List of Document objects from all supported files
        """
        if not os.path.exists(directory_path):
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        all_documents = []
        
        for filename in os.listdir(directory_path):
            file_path = os.path.join(directory_path, filename)
            
            if os.path.isfile(file_path):
                file_ext = os.path.splitext(filename)[1].lower()
                
                if file_ext in self.supported_extensions:
                    try:
                        if file_ext == '.pdf':
                            documents = self.load_pdf(file_path)
                            all_documents.extend(documents)
                        elif file_ext == '.txt':
                            documents = self.load_text(file_path)
                            all_documents.extend(documents)
                    except Exception as e:
                        print(f"⚠️  Warning: Could not load {filename}: {str(e)}")
                        continue
        
        print(f"📚 Total documents loaded: {len(all_documents)}")
        return all_documents
    
    def load_single_document(self, file_path: str) -> List[Document]:
        """
        Load a single document based on its file extension.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            List of Document objects
        """
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            return self.load_pdf(file_path)
        elif file_ext == '.txt':
            return self.load_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}. Supported types: {self.supported_extensions}")


# Future extensibility for other document types
class NotionLoader:
    """Placeholder for future Notion integration."""
    
    @staticmethod
    def load_notion_page(page_url: str) -> List[Document]:
        """Load a Notion page (to be implemented)."""
        raise NotImplementedError("Notion loader not yet implemented")


class GoogleDocsLoader:
    """Placeholder for future Google Docs integration."""
    
    @staticmethod
    def load_google_doc(doc_id: str) -> List[Document]:
        """Load a Google Doc (to be implemented)."""
        raise NotImplementedError("Google Docs loader not yet implemented")
