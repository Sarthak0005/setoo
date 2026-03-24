# from rest_framework import viewsets, status
# from rest_framework.decorators import action, api_view
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated, AllowAny
# from django.views.decorators.csrf import csrf_exempt
# import asyncio
# import time
# import logging
# import traceback

# from .models import Conversation, Message, RAGContext, AgentResponse
# from .serializers import (
#     ConversationSerializer, MessageSerializer,
#     ChatMessageInputSerializer, RAGContextSerializer, AgentResponseSerializer
# )
# from services.rag_service import RAGService
# from services.agent_orchestrator import AgentOrchestrator

# logger = logging.getLogger(__name__)


# class ConversationViewSet(viewsets.ModelViewSet):
#     """Handle conversation management."""
    
#     serializer_class = ConversationSerializer
#     permission_classes = [IsAuthenticated]
   

#     def get_queryset(self):
#         """Return conversations for the current user."""
#         return Conversation.objects.filter(user=self.request.user)

#     def perform_create(self, serializer):
#         """Create conversation for the current user."""
#         serializer.save(user=self.request.user)

#     def list(self, request, *args, **kwargs):
#         """List all conversations for the user with proper response format."""
#         queryset = self.filter_queryset(self.get_queryset())
#         serializer = self.get_serializer(queryset, many=True)
#         return Response({
#             'success': True,
#             'message': 'Conversations retrieved successfully',
#             'data': serializer.data
#         })

#     def retrieve(self, request, *args, **kwargs):
#         """Retrieve a specific conversation with proper response format."""
#         instance = self.get_object()
#         serializer = self.get_serializer(instance)
#         return Response({
#             'success': True,
#             'message': 'Conversation retrieved successfully',
#             'data': serializer.data
#         })

#     @csrf_exempt
#     @action(detail=False, methods=['post'])
#     def create_conversation(self, request):
#         """Create a new conversation."""
        
#         try:
#             title = request.data.get('title', 'New Conversation') if request.data else 'New Conversation'
#             conversation = Conversation.objects.create(
#                 user=request.user,
#                 title=title
#             )
#             logger.debug(f"✅ Conversation created with ID: {conversation.id}, Title: {title}")
            
#             serializer = ConversationSerializer(conversation)
#             response_data = {
#                 'success': True,
#                 'message': 'Conversation created successfully',
#                 'data': serializer.data
#             }
#             return Response(response_data, status=status.HTTP_201_CREATED)
#         except Exception as e:
#             logger.error(f"Error creating conversation: {str(e)}", exc_info=True)
#             return Response(
#                 {'success': False, 'error': f'Error creating conversation: {str(e)}'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#     @csrf_exempt
#     @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
#     def send_message(self, request, pk=None):
#         """Send a message to the conversation and get a response."""
#         conversation = self.get_object()
        
#         serializer = ChatMessageInputSerializer(data=request.data)
#         if not serializer.is_valid():
#             return Response(
#                 {'success': False, 'error': 'Validation failed', 'details': serializer.errors},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         user_message_content = serializer.validated_data['content']

#         try:
#             # Create user message
#             user_message = Message.objects.create(
#                 conversation=conversation,
#                 role='user',
#                 content=user_message_content
#             )

#             # Initialize services
#             rag_service = RAGService()
#             agent_orchestrator = AgentOrchestrator()

#             start_time = time.time()

#             # Retrieve context (both vector and relational)
#             vector_context, relational_context = rag_service.retrieve_context(user_message_content)
#             retrieval_time = time.time() - start_time

#             # Determine source type
#             source_type = 'both' if vector_context and relational_context else \
#                          ('vector' if vector_context else ('relational' if relational_context else 'both'))

#             # Create RAG context record
#             rag_context = RAGContext.objects.create(
#                 message=user_message,
#                 source_type=source_type,
#                 vector_sources=vector_context or [],
#                 relational_sources=relational_context or [],
#                 retrieval_time=retrieval_time
#             )

#             # Get conversation history for context
#             conversation_history = Message.objects.filter(
#                 conversation=conversation
#             ).exclude(id=user_message.id).order_by('created_at')[:10]

#             # Run agents in parallel
#             agent_responses_data = agent_orchestrator.orchestrate(
#                 user_query=user_message_content,
#                 vector_context=vector_context,
#                 relational_context=relational_context,
#                 conversation_history=[
#                     {'role': msg.role, 'content': msg.content}
#                     for msg in conversation_history
#                 ]
#             )

#             # Save agent responses
#             agent_responses = []
#             for agent_type, response_data in agent_responses_data.items():
#                 agent_response = AgentResponse.objects.create(
#                     message=user_message,
#                     agent_type=agent_type,
#                     response_text=response_data['response'],
#                     confidence_score=response_data.get('confidence', 0.5),
#                     generation_time=response_data.get('generation_time', 0),
#                     tokens_used=response_data.get('tokens_used', 0)
#                 )
#                 agent_responses.append(agent_response)

#             # Select best response (evaluator logic)
#             best_response = agent_orchestrator.evaluate_responses(
#                 agent_responses_data,
#                 user_message_content
#             )

#             # Create final assistant message
#             assistant_message = Message.objects.create(
#                 conversation=conversation,
#                 role='assistant',
#                 content=best_response['response'],
#                 tokens_used=best_response.get('tokens_used', 0)
#             )

#             # Update conversation timestamp
#             conversation.updated_at = time.time()
#             conversation.save()

#             # Calculate total response time
#             total_time = time.time() - start_time

#             return Response({
#                 'success': True,
#                 'message': 'Message sent successfully',
#                 'data': {
#                     'user_message': MessageSerializer(user_message).data,
#                     'assistant_message': MessageSerializer(assistant_message).data,
#                     'agent_responses': AgentResponseSerializer(agent_responses, many=True).data,
#                     'response_time': total_time,
#                     'rag_context': RAGContextSerializer(rag_context).data
#                 }
#             }, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {'success': False, 'error': f'Error generating response: {str(e)}'},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     @action(detail=True, methods=['delete'], permission_classes=[IsAuthenticated])
#     def delete_message(self, request, pk=None):
#         """Delete a specific message."""
#         conversation = self.get_object()
#         message_id = request.data.get('message_id')
#         try:
#             message = Message.objects.get(id=message_id, conversation=conversation)
#             message.delete()
#             return Response(
#                 {'success': True, 'message': 'Message deleted successfully'},
#                 status=status.HTTP_200_OK
#             )
#         except Message.DoesNotExist:
#             return Response(
#                 {'success': False, 'error': 'Message not found'},
#                 status=status.HTTP_404_NOT_FOUND
#             )

from rest_framework.views import APIView
from rest_framework.response import Response
from .chat_pipeline import rag_chat
from .structure_knowledge.sql_agent import sql_agent
from concurrent.futures import ThreadPoolExecutor
from .evaluator_agent import evaluator_agent

class ChatbotView(APIView):

    def post(self, request):
        query = request.data.get("query")
        
        history = request.data.get("history", [])

        if not query:
            return Response({"error": "Query is required"}, status=400)
        
        # 🔥 Run agents in parallel HERE
        with ThreadPoolExecutor() as executor:
            sql_future = executor.submit(sql_agent, query)
            vector_future = executor.submit(rag_chat, query,history)

            sql_output = sql_future.result()
            vector_output = vector_future.result()
        # 🔥 Evaluator decides
        final_answer = evaluator_agent(
            query,
            sql_output,
            vector_output
        )

            # vector_answer = rag_chat(query,history)
            # sql_answer = sql_agent(query)
        
        return Response({
            "query": query,
            "answer": final_answer
        })