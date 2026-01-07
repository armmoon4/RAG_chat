from django.apps import AppConfig


class RagConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.rag'
    
    def ready(self):
        """Initialize vector store on app startup"""
        # Import here to avoid circular imports
        from .vector_store import get_vector_store
        
        # Initialize vector store
        try:
            get_vector_store()
            print("RAG vector store initialized")
        except Exception as e:
            print(f"Warning: Could not initialize vector store: {e}")
