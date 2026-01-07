from django.contrib import admin
from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at']
    fields = ['title', 'content', 'metadata', 'is_active', 'created_at', 'updated_at']
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # Trigger reindexing after save
        from .vector_store import get_vector_store
        vector_store = get_vector_store()
        vector_store.rebuild_from_db()
