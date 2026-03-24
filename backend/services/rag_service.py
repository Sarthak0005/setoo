# """
# RAG (Retrieval-Augmented Generation) service.
# Handles retrieval from both vector database (Pinecone) and relational database (PostgreSQL).
# """

# import logging
# from pinecone import Pinecone
# from django.conf import settings
# from sentence_transformers import SentenceTransformer

# from apps.knowledge.models import InterviewQuestion, GameArchetype

# logger = logging.getLogger(__name__)


# class RAGService:
#     """Unified RAG service combining vector and relational database retrieval."""

#     def __init__(self):
#         """Initialize RAG service with embedding model and Pinecone client."""
#         try:
#             self.embedding_model = SentenceTransformer(settings.HF_EMBEDDING_MODEL)
            
#             # Initialize Pinecone client
#             self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
#             self.index = self.pc.Index(settings.PINECONE_INDEX_NAME)
#             logger.info("RAG service initialized successfully")
#         except Exception as e:
#             logger.error(f"Failed to initialize RAG service: {e}")
#             raise

#     def retrieve_context(self, query, top_k_vector=5, top_k_relational=5):
#         """
#         Retrieve context from both vector and relational databases.
        
#         Args:
#             query (str): User query
#             top_k_vector (int): Number of top vectors to retrieve
#             top_k_relational (int): Number of top relational records to retrieve
            
#         Returns:
#             Tuple[List, List]: (vector_context, relational_context)
#         """
#         vector_context = self._retrieve_from_vector_db(query, top_k_vector)
#         relational_context = self._retrieve_from_relational_db(query, top_k_relational)
        
#         return vector_context, relational_context

#     def _retrieve_from_vector_db(self, query, top_k=5):
#         """
#         Retrieve relevant documents from Pinecone vector database.
        
#         Args:
#             query (str): User query
#             top_k (int): Number of top results
            
#         Returns:
#             List[Dict]: Retrieved documents with metadata
#         """
#         try:
#             # Generate query embedding
#             query_embedding = self.embedding_model.encode(query).tolist()

#             # Search Pinecone
#             results = self.index.query(
#                 vector=query_embedding,
#                 top_k=top_k,
#                 include_metadata=True
#             )

#             # Format results
#             context = []
#             for match in results['matches']:
#                 context.append({
#                     'id': match['id'],
#                     'score': match['score'],
#                     'text': match['metadata'].get('text', ''),
#                     'document_title': match['metadata'].get('document_title', ''),
#                     'source': 'vector_db'
#                 })

#             logger.debug(f"Retrieved {len(context)} vectors from Pinecone")
#             return context

#         except Exception as e:
#             logger.error(f"Error retrieving from vector database: {e}")
#             return []

#     def _retrieve_from_relational_db(self, query, top_k=5):
#         """
#         Retrieve relevant records from PostgreSQL relational database.
        
#         Args:
#             query (str): User query
#             top_k (int): Number of top results
            
#         Returns:
#             List[Dict]: Retrieved records with metadata
#         """
#         try:
#             context = []

#             # Retrieve interview questions
#             questions = InterviewQuestion.objects.all()[:top_k]
#             for question in questions:
#                 context.append({
#                     'type': 'interview_question',
#                     'id': question.id,
#                     'question': question.question_text,
#                     'question_type': question.question_type,
#                     'difficulty': question.difficulty,
#                     'suggested_answer': question.suggested_answer,
#                     'keywords': question.keywords,
#                     'source': 'relational_db'
#                 })

#             # Retrieve game archetypes
#             archetypes = GameArchetype.objects.all()[:top_k]
#             for archetype in archetypes:
#                 context.append({
#                     'type': 'game_archetype',
#                     'id': archetype.id,
#                     'name': archetype.name,
#                     'description': archetype.description,
#                     'traits': archetype.traits,
#                     'skills': archetype.skills,
#                     'source': 'relational_db'
#                 })

#             logger.debug(f"Retrieved {len(context)} records from relational database")
#             return context

#         except Exception as e:
#             logger.error(f"Error retrieving from relational database: {e}")
#             return []
