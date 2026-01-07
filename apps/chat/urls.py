from django.urls import path
from . import views

urlpatterns = [
    path('chat-history/', views.ChatHistoryAPI.as_view(), name='chat_history'),
    path('chat-history/<int:session_id>/', views.ChatSessionDetailAPI.as_view(), name='chat_session_detail'),
    path('chat/', views.ChatAPI.as_view(), name='chat'),
]
