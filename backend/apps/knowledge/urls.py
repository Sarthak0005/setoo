from django.urls import path
from .views import UploadDocumentView

urlpatterns = [
    path('documents/', UploadDocumentView.as_view(), name='upload'),
]