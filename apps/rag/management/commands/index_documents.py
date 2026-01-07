from django.core.management.base import BaseCommand
from apps.rag.models import Document
from apps.rag.vector_store import get_vector_store


class Command(BaseCommand):
    help = 'Index or reindex all documents in the vector store'

    def add_arguments(self, parser):
        parser.add_argument(
            '--rebuild',
            action='store_true',
            help='Rebuild the entire index from scratch',
        )

    def handle(self, *args, **options):
        vector_store = get_vector_store()
        
        if options['rebuild']:
            self.stdout.write('Rebuilding vector store from database...')
            vector_store.rebuild_from_db()
            self.stdout.write(self.style.SUCCESS('Vector store rebuilt successfully'))
        else:
            # Add sample documents if database is empty
            doc_count = Document.objects.count()
            
            if doc_count == 0:
                self.stdout.write('No documents found. Creating sample documents...')
                self._create_sample_documents()
            
            self.stdout.write('Indexing documents...')
            vector_store.rebuild_from_db()
            self.stdout.write(self.style.SUCCESS(f'Successfully indexed {Document.objects.count()} documents'))
    
    def _create_sample_documents(self):
        """Create some sample FAQ documents for testing"""
        sample_docs = [
            {
                'title': 'What is RAG?',
                'content': (
                    'RAG stands for Retrieval-Augmented Generation. It is a technique that combines '
                    'information retrieval with text generation. The system first retrieves relevant '
                    'documents from a knowledge base, then uses those documents as context to generate '
                    'more accurate and informed responses using a language model like GPT.'
                ),
                'metadata': {'category': 'AI', 'tags': ['RAG', 'AI', 'ML']}
            },
            {
                'title': 'How to use this chatbot?',
                'content': (
                    'To use this chatbot: 1) First, sign up or log in to your account. '
                    '2) Send a message through the /chat endpoint with your question. '
                    '3) The chatbot will search our knowledge base and provide an intelligent response. '
                    '4) You can view your chat history anytime using the /chat-history endpoint. '
                    '5) All your conversations are saved and organized by session.'
                ),
                'metadata': {'category': 'Help', 'tags': ['tutorial', 'guide']}
            },
            {
                'title': 'API Authentication',
                'content': (
                    'This API uses JWT (JSON Web Token) authentication. After signing up or logging in, '
                    'you will receive an access token and a refresh token. Include the access token in '
                    'the Authorization header as "Bearer <token>" for all authenticated requests. '
                    'Access tokens expire after 1 hour. Use the refresh token to get a new access token '
                    'without logging in again.'
                ),
                'metadata': {'category': 'Technical', 'tags': ['authentication', 'JWT', 'security']}
            },
            {
                'title': 'Chat History Management',
                'content': (
                    'Your chat history is automatically organized into sessions. Each conversation creates '
                    'a new session with a title based on your first message. You can: '
                    '1) View all your chat sessions using GET /chat-history '
                    '2) View messages in a specific session using GET /chat-history/{session_id} '
                    '3) Continue an existing conversation by providing the session_id in your chat request '
                    '4) Delete old sessions using DELETE /chat-history/{session_id}'
                ),
                'metadata': {'category': 'Features', 'tags': ['chat', 'history', 'sessions']}
            },
            {
                'title': 'Troubleshooting Common Issues',
                'content': (
                    'Common issues and solutions: '
                    '1) "Invalid credentials" - Check your email and password are correct. '
                    '2) "Token expired" - Use your refresh token to get a new access token. '
                    '3) "No documents found" - The chatbot will still provide a general response using AI. '
                    '4) Slow responses - The first request may be slower due to model loading. '
                    '5) If you encounter persistent errors, check that your API key is configured correctly.'
                ),
                'metadata': {'category': 'Support', 'tags': ['troubleshooting', 'errors', 'help']}
            },
        ]
        
        for doc_data in sample_docs:
            Document.objects.create(**doc_data)
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(sample_docs)} sample documents'))
