#!/usr/bin/env python3
"""
Personal Knowledge Search Bot - Main CLI Application
A simple interactive CLI for querying your personal knowledge base.
"""

import os
import sys
from typing import Optional
from loaders import DocumentLoader
from retriever import KnowledgeRetriever
from config import get_config


class KnowledgeBot:
    """Main CLI application for the Personal Knowledge Search Bot."""
    
    def __init__(self, data_dir: Optional[str] = None, index_path: Optional[str] = None):
        """
        Initialize the Knowledge Bot.
        
        Args:
            data_dir: Directory containing documents (uses config default if None)
            index_path: Path to save/load the FAISS index (uses config default if None)
        """
        # Load configuration
        self.config = get_config()
        
        # Override config with provided values
        if data_dir:
            self.config.data_dir = data_dir
        if index_path:
            self.config.vector_store_path = index_path
        
        self.document_loader = DocumentLoader()
        self.retriever: Optional[KnowledgeRetriever] = None
        
        # Print configuration
        self.config.print_config()
    
    def setup_knowledge_base(self) -> bool:
        """
        Set up the knowledge base by loading documents and creating/loading the vector store.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Initialize retriever
            self.retriever = KnowledgeRetriever(self.config)
            
            # Try to load existing vector store first
            if self.retriever.load_vectorstore():
                print("✅ Using existing knowledge base")
            else:
                # Create new vector store from documents
                if not os.path.exists(self.config.data_dir):
                    print(f"❌ Data directory not found: {self.config.data_dir}")
                    return False
                
                print(f"📁 Loading documents from {self.config.data_dir}...")
                documents = self.document_loader.load_documents_from_directory(self.config.data_dir)
                
                if not documents:
                    print(f"❌ No documents found in {self.config.data_dir}")
                    print("Please add some PDF or text files to the data directory")
                    return False
                
                # Create vector store
                self.retriever.create_vectorstore(documents)
                print("✅ Knowledge base created successfully")
            
            # Set up QA chain
            self.retriever.setup_qa_chain()
            return True
            
        except Exception as e:
            print(f"❌ Error setting up knowledge base: {str(e)}")
            return False
    
    def display_sources(self, source_docs, max_length: int = 200):
        """
        Display source documents in a formatted way.
        
        Args:
            source_docs: List of source documents
            max_length: Maximum length of document preview
        """
        if not source_docs:
            return
        
        print("\n📚 Sources:")
        print("─" * 50)
        
        for i, doc in enumerate(source_docs, 1):
            # Extract source information
            source = doc.metadata.get('source', 'Unknown')
            page = doc.metadata.get('page', 'Unknown')
            
            # Truncate content for display
            content = doc.page_content
            if len(content) > max_length:
                content = content[:max_length] + "..."
            
            print(f"{i}. 📄 {os.path.basename(source)} (Page {page})")
            print(f"   {content}")
            print()
    
    def run_interactive_session(self):
        """Run the interactive Q&A session."""
        print("\n🤖 Personal Knowledge Search Bot")
        print("=" * 50)
        print("Ask me anything about your documents!")
        print("Type 'exit' to quit, 'help' for more options")
        print("─" * 50)
        
        while True:
            try:
                # Get user input
                question = input("\n❓ Your question: ").strip()
                
                # Handle special commands
                if question.lower() in ['exit', 'quit', 'q']:
                    print("👋 Goodbye!")
                    break
                elif question.lower() in ['help', 'h']:
                    self.show_help()
                    continue
                elif question.lower() in ['sources', 'src']:
                    self.show_source_info()
                    continue
                elif question.lower() in ['config', 'cfg']:
                    self.config.print_config()
                    continue
                elif not question:
                    print("Please enter a question or type 'help' for options")
                    continue
                
                # Query the knowledge base
                print("🔍 Searching knowledge base...")
                answer, source_docs = self.retriever.query(question)
                
                # Display results
                print(f"\n💡 Answer:")
                print("─" * 30)
                print(answer)
                
                # Display sources
                self.display_sources(source_docs)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")
                print("Please try again or type 'help' for options")
    
    def show_help(self):
        """Display help information."""
        print("\n📖 Help - Available Commands:")
        print("─" * 40)
        print("• Ask any question about your documents")
        print("• 'sources' or 'src' - Show information about loaded documents")
        print("• 'config' - Show current configuration")
        print("• 'help' or 'h' - Show this help message")
        print("• 'exit', 'quit', or 'q' - Exit the application")
        print("• Ctrl+C - Force exit")
    
    def show_source_info(self):
        """Show information about loaded documents."""
        if not self.retriever or not self.retriever.vectorstore:
            print("❌ No knowledge base loaded")
            return
        
        try:
            # Get some sample documents to show source info
            sample_docs = self.retriever.get_similar_documents("sample query", k=10)
            
            # Extract unique sources
            sources = {}
            for doc in sample_docs:
                source = doc.metadata.get('source', 'Unknown')
                page = doc.metadata.get('page', 'Unknown')
                
                if source not in sources:
                    sources[source] = []
                sources[source].append(page)
            
            print(f"\n📚 Loaded Documents ({len(sources)} files):")
            print("─" * 50)
            
            for source, pages in sources.items():
                filename = os.path.basename(source)
                page_range = f"Pages: {min(pages)}-{max(pages)}" if pages else "Unknown pages"
                print(f"• {filename} ({page_range})")
            
        except Exception as e:
            print(f"❌ Error getting source info: {str(e)}")


def main():
    """Main entry point for the application."""
    # Get data directory from command line or use default
    data_dir = sys.argv[1] if len(sys.argv) > 1 else "data"
    
    # Initialize and run the bot
    bot = KnowledgeBot(data_dir=data_dir)
    
    print("🚀 Starting Personal Knowledge Search Bot...")
    
    # Set up knowledge base
    if not bot.setup_knowledge_base():
        print("❌ Failed to set up knowledge base. Exiting.")
        sys.exit(1)
    
    # Run interactive session
    bot.run_interactive_session()


if __name__ == "__main__":
    main()
