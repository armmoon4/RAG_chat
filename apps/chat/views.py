from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import ChatSession, Message
from .serializers import (
    ChatSessionSerializer, 
    ChatSessionListSerializer,
    MessageSerializer,
    ChatRequestSerializer
)
from apps.rag.pipeline import RAGPipeline


class ChatHistoryAPI(APIView):
    """Retrieve all chat sessions for the logged-in user"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        sessions = ChatSession.objects.filter(user=request.user)
        serializer = ChatSessionListSerializer(sessions, many=True)
        return Response(serializer.data)


class ChatSessionDetailAPI(APIView):
    """Get details of a specific chat session"""
    permission_classes = [IsAuthenticated]

    def get(self, request, session_id):
        session = get_object_or_404(ChatSession, id=session_id, user=request.user)
        serializer = ChatSessionSerializer(session)
        return Response(serializer.data)
    
    def delete(self, request, session_id):
        """Delete a chat session"""
        session = get_object_or_404(ChatSession, id=session_id, user=request.user)
        session.delete()
        return Response({
            'message': 'Chat session deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)


class ChatAPI(APIView):
    """Send a message to the chatbot and receive a response"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        user_message = serializer.validated_data['message']
        session_id = serializer.validated_data.get('session_id')
        
        # Get or create chat session
        if session_id:
            session = get_object_or_404(ChatSession, id=session_id, user=request.user)
        else:
            # Create new session with title from first message
            title = user_message[:50] + '...' if len(user_message) > 50 else user_message
            session = ChatSession.objects.create(user=request.user, title=title)
        
        # Save user message
        user_msg = Message.objects.create(
            session=session,
            role='user',
            content=user_message
        )
        
        # Get RAG pipeline response
        try:
            rag_pipeline = RAGPipeline()
            
            # Get previous messages for context
            previous_messages = list(session.messages.filter(
                created_at__lt=user_msg.created_at
            ).order_by('-created_at')[:5].values('role', 'content'))
            
            response_data = rag_pipeline.generate_response(
                query=user_message,
                chat_history=previous_messages[::-1]  # Reverse to chronological order
            )
            
            # Save assistant response
            assistant_msg = Message.objects.create(
                session=session,
                role='assistant',
                content=response_data['response'],
                retrieved_documents=response_data.get('retrieved_docs', [])
            )
            
            # Update session timestamp
            session.save()
            
            return Response({
                'session_id': session.id,
                'user_message': MessageSerializer(user_msg).data,
                'assistant_message': MessageSerializer(assistant_msg).data,
                'rag_metadata': {
                    'documents_found': len(response_data.get('retrieved_docs', [])),
                    'used_fallback': response_data.get('used_fallback', False)
                }
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            # If RAG fails, return error but don't delete the user message
            error_msg = str(e)
            
            # Determine appropriate status code based on error type
            if "quota exceeded" in error_msg.lower():
                status_code = status.HTTP_402_PAYMENT_REQUIRED
            elif "authentication" in error_msg.lower() or "invalid" in error_msg.lower():
                status_code = status.HTTP_401_UNAUTHORIZED
            else:
                status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            
            return Response({
                'error': 'Failed to generate response',
                'detail': error_msg,
                'session_id': session.id
            }, status=status_code)

