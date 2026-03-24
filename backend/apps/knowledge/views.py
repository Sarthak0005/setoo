# from rest_framework import viewsets, status
# from rest_framework.decorators import action
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated
# from rest_framework.parsers import MultiPartParser, FormParser

# from .models import Document, InterviewQuestion, GameArchetype, StatSystem
# from .serializers import (
#     DocumentSerializer, InterviewQuestionSerializer,
#     GameArchetypeSerializer, StatSystemSerializer
# )
# from services.document_service import DocumentService


# class DocumentViewSet(viewsets.ModelViewSet):
#     """Handle document upload and management."""
#     serializer_class = DocumentSerializer
#     permission_classes = [IsAuthenticated]
#     parser_classes = (MultiPartParser, FormParser)
    
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.document_service = DocumentService()

#     def get_queryset(self):
#         """Return documents uploaded by the current user."""
#         print("get document")
#         return Document.objects.filter(uploaded_by=self.request.user)

#     def perform_create(self, serializer):
#         """Create document and process it."""
#         print("FILES:", self.request.FILES)
#         document = serializer.save(uploaded_by=self.request.user)
#         print(document.file)
#         # if not document.file:
#         #     raise ValueError("File not uploaded")
#         # Process document asynchronously (in production, use Celery)
#         try:
#             self.document_service.process_document(document)
#             document.is_processed = True
#             document.save()
#         except Exception as e:
            
#             document.is_processed = False
#             document.save()
#             raise

#     @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
#     def index(self, request, pk=None):
#         """Index document chunks to vector database."""
#         document = self.get_object()
#         try:
#             print("Index")
#             self.document_service.index_document_to_pinecone(document)
#             document.is_indexed = True
#             document.save()
#             return Response({'message': 'Document indexed successfully'})
#         except Exception as e:
#             return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


# class InterviewQuestionViewSet(viewsets.ReadOnlyModelViewSet):
#     """Retrieve interview questions from database."""
#     queryset = InterviewQuestion.objects.all()
#     serializer_class = InterviewQuestionSerializer
#     permission_classes = [IsAuthenticated]

#     def get_queryset(self):
#         """Filter questions by type and difficulty."""
#         queryset = InterviewQuestion.objects.all()
        
#         question_type = self.request.query_params.get('type', None)
#         if question_type:
#             queryset = queryset.filter(question_type=question_type)

#         difficulty = self.request.query_params.get('difficulty', None)
#         if difficulty:
#             queryset = queryset.filter(difficulty=difficulty)

#         return queryset

#     @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
#     def by_type(self, request):
#         """Get all questions grouped by type."""
#         question_types = InterviewQuestion.objects.values_list('question_type', flat=True).distinct()
#         result = {}
#         for qtype in question_types:
#             result[qtype] = InterviewQuestionSerializer(
#                 InterviewQuestion.objects.filter(question_type=qtype),
#                 many=True
#             ).data
#         return Response(result)


# class GameArchetypeViewSet(viewsets.ReadOnlyModelViewSet):
#     """Retrieve game archetypes."""
#     queryset = GameArchetype.objects.all()
#     serializer_class = GameArchetypeSerializer
#     permission_classes = [IsAuthenticated]


# class StatSystemViewSet(viewsets.ReadOnlyModelViewSet):
#     """Retrieve stat systems."""
#     queryset = StatSystem.objects.all()
#     serializer_class = StatSystemSerializer
#     permission_classes = [IsAuthenticated]



from rest_framework.views import APIView
from rest_framework.response import Response
from django.core.files.storage import default_storage
from .pipeline import process_document


class UploadDocumentView(APIView):

    def post(self, request):
        file = request.FILES.get('file')

        file_path = default_storage.save(file.name, file)

        full_path = default_storage.path(file_path)

        process_document(full_path)

        return Response({"message": "Document processed successfully"})
