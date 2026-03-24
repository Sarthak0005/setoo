"""
Document service for processing PDFs and extracting text.
"""

import logging
from pathlib import Path
import PyPDF2
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from django.conf import settings

from apps.knowledge.models import DocumentChunk

logger = logging.getLogger(__name__)


class DocumentService:
    """Service for document processing and vector indexing."""
    

    def __init__(self):
        """Initialize document service with embedding model and Pinecone client."""
        try:
            self.embedding_model = SentenceTransformer(settings.HF_EMBEDDING_MODEL)
            logger.info(f"Embedding model initialized: {settings.HF_EMBEDDING_MODEL}")
        except Exception as e:
            logger.error(f"Failed to initialize embedding model: {e}")
            raise

        # Initialize Pinecone client
        try:
            self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
            logger.info("Pinecone client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone client: {e}")
            raise

    def process_document(self, document):
        """
        Process document and extract text chunks.
        
        Args:
            document (Document): Document instance to process
        """
        try:
            # Get file path
            print("in process document")
            file_path = document.file.path
            print("file path=",file_path)
            # Extract text based on file type
            if document.document_type == 'pdf':
                text_chunks = self._extract_pdf_text(file_path)
            elif document.document_type == 'text':
                text_chunks = self._extract_text_file(file_path)
            else:
                text_chunks = self._extract_text_file(file_path)

            # Save chunks to database
            for index, chunk_text in enumerate(text_chunks):
                try:

                    DocumentChunk.objects.create(
                        document=document,
                        chunk_index=index,
                        text=chunk_text,
                        tokens_count=len(chunk_text.split())  # Rough token count
                    )
                except Exception as e:
                    print("error in saving chunks",e)
                   
            logger.info(f"Document {document.id} processed with {len(text_chunks)} chunks")
            return text_chunks

        except Exception as e:
            logger.error(f"Error processing document {document.id}: {e}")
            raise

    def index_document_to_pinecone(self, document):
        """
        Index document chunks to Pinecone vector database.
        
        Args:
            document (Document): Document instance to index
        """
        try:
            # Get or create index
            print("Creating Index")
            index_name = settings.PINECONE_INDEX_NAME
            indexes_response = self.pc.list_indexes()
            existing_indexes = [idx.name for idx in indexes_response.indexes] if hasattr(indexes_response, 'indexes') else []
            print(index_name)
            if index_name not in existing_indexes:
                self.pc.create_index(
                    name=index_name,
                    dimension=384,  # Dimension for all-MiniLM-L6-v2
                    metric='cosine'
                )
                logger.info(f"Created Pinecone index: {index_name}")

            index = self.pc.Index(index_name)

            # Get document chunks
            chunks = DocumentChunk.objects.filter(document=document)

            # Generate embeddings and upload to Pinecone
            vectors_to_upsert = []
            for chunk in chunks:
                # Generate embedding
                embedding = self.embedding_model.encode(chunk.text).tolist()

                # Prepare vector for Pinecone
                vector_id = f"doc_{document.id}_chunk_{chunk.chunk_index}"
                metadata = {
                    'document_id': document.id,
                    'document_title': document.title,
                    'chunk_index': chunk.chunk_index,
                    'text': chunk.text[:1000],  # Store first 1000 chars for reference
                }

                vectors_to_upsert.append((vector_id, embedding, metadata))

                # Update chunk with Pinecone ID
                chunk.pinecone_id = vector_id
                chunk.save()

            # Upsert vectors in batches
            batch_size = 100
            for i in range(0, len(vectors_to_upsert), batch_size):
                batch = vectors_to_upsert[i:i + batch_size]
                index.upsert(vectors=batch)

            logger.info(f"Indexed {len(vectors_to_upsert)} vectors for document {document.id}")

        except Exception as e:
            logger.error(f"Error indexing document {document.id} to Pinecone: {e}")
            raise

    @staticmethod
    def _extract_pdf_text(file_path, chunk_size=500):
        """
        Extract text from PDF file.
        
        Args:
            file_path (str): Path to PDF file
            chunk_size (int): Number of words per chunk
            
        Returns:
            List[str]: List of text chunks
        """
        try:
            text = ""
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    text += page.extract_text() + "\n"

            # Split into chunks
            chunks = DocumentService._chunk_text(text, chunk_size)
            return chunks

        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
            raise

    @staticmethod
    def _extract_text_file(file_path, chunk_size=500):
        """
        Extract text from text file.
        
        Args:
            file_path (str): Path to text file
            chunk_size (int): Number of words per chunk
            
        Returns:
            List[str]: List of text chunks
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()

            chunks = DocumentService._chunk_text(text, chunk_size)
            return chunks

        except Exception as e:
            logger.error(f"Error extracting text file: {e}")
            raise

    @staticmethod
    def _chunk_text(text, chunk_size=500, overlap=50):
        """
        Split text into overlapping chunks.
        
        Args:
            text (str): Text to chunk
            chunk_size (int): Number of words per chunk
            overlap (int): Number of overlapping words between chunks
            
        Returns:
            List[str]: List of text chunks
        """
        words = text.split()
        chunks = []

        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)

        return chunks
