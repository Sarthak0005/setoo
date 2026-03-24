# from django.urls import path
# from rest_framework.routers import SimpleRouter
# from .views import ConversationViewSet

# router = SimpleRouter()
# router.register(r'conversations', ConversationViewSet, basename='conversation')

# urlpatterns = [
#     path('', include(router.urls)),
# ]

from django.urls import path
from .views import ChatbotView

urlpatterns = [
    path('conversations/', ChatbotView.as_view(), name='conversations'),
]