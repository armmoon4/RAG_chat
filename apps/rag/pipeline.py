import openai
import google.generativeai as genai
from django.conf import settings
from .vector_store import get_vector_store
import time


class RAGPipeline:
    """
    Retrieval-Augmented Generation pipeline
    Supports both OpenAI and Google Gemini as AI providers
    """
    
    def __init__(self):
        self.vector_store = get_vector_store()
        self.ai_provider = settings.AI_PROVIDER
        
        # Configure based on selected provider
        if self.ai_provider == 'openai':
            self.openai_api_key = settings.OPENAI_API_KEY
            if self.openai_api_key:
                openai.api_key = self.openai_api_key
        elif self.ai_provider == 'gemini':
            self.gemini_api_key = settings.GEMINI_API_KEY
            if self.gemini_api_key:
                genai.configure(api_key=self.gemini_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-pro')

    
    def generate_response(self, query, chat_history=None, k=None):
        """
        Generate a response using RAG pipeline
        
        Args:
            query: User's question/message
            chat_history: List of previous messages for context
            k: Number of documents to retrieve (defaults to settings)
            
        Returns:
            dict with 'response', 'retrieved_docs', 'used_fallback', 'latency'
        """
        start_time = time.time()
        
        # Get number of documents to retrieve
        if k is None:
            k = settings.TOP_K_DOCUMENTS
        
        # Step 1: Retrieve relevant documents
        retrieved_docs = self.vector_store.search(query, k=k)
        
        # Step 2: Format context from retrieved documents
        context = self._format_context(retrieved_docs)
        
        # Step 3: Generate response using configured AI provider
        has_api_key = (
            (self.ai_provider == 'openai' and self.openai_api_key) or
            (self.ai_provider == 'gemini' and self.gemini_api_key)
        )
        
        if has_api_key:
            if self.ai_provider == 'openai':
                response = self._generate_with_openai(
                    query=query,
                    context=context,
                    chat_history=chat_history,
                    has_documents=len(retrieved_docs) > 0
                )
            else:  # gemini
                response = self._generate_with_gemini(
                    query=query,
                    context=context,
                    chat_history=chat_history,
                    has_documents=len(retrieved_docs) > 0
                )
            used_fallback = len(retrieved_docs) == 0
        else:
            # Fallback if no API key
            response = self._generate_fallback_response(query, retrieved_docs)
            used_fallback = True
        
        latency = time.time() - start_time
        
        return {
            'response': response,
            'retrieved_docs': [
                {
                    'id': doc.get('id'),
                    'title': doc.get('title'),
                    'content': doc.get('content')[:200] + '...' if len(doc.get('content', '')) > 200 else doc.get('content'),
                    'similarity_score': doc.get('similarity_score')
                }
                for doc in retrieved_docs
            ],
            'used_fallback': used_fallback,
            'latency': round(latency, 2)
        }

    
    def _format_context(self, documents):
        """Format retrieved documents into context string"""
        if not documents:
            return ""
        
        context_parts = ["Here are some relevant documents that might help answer the question:\n"]
        
        for i, doc in enumerate(documents, 1):
            context_parts.append(f"\nDocument {i}: {doc['title']}")
            context_parts.append(f"{doc['content']}\n")
        
        return "\n".join(context_parts)
    
    def _generate_with_openai(self, query, context, chat_history=None, has_documents=True):
        """Generate response using OpenAI GPT"""
        
        # Build system message
        if has_documents:
            system_message = (
                "You are a helpful AI assistant. Use the provided documents to answer the user's question. "
                "If the documents don't contain relevant information, you can provide a general answer "
                "but mention that it's not based on the provided documents."
            )
        else:
            system_message = (
                "You are a helpful AI assistant. No relevant documents were found for this query, "
                "so provide the best general answer you can based on your knowledge."
            )
        
        # Build messages for OpenAI API
        messages = [{"role": "system", "content": system_message}]
        
        # Add chat history if provided
        if chat_history:
            for msg in chat_history[-5:]:  # Last 5 messages
                messages.append({
                    "role": msg.get('role', 'user'),
                    "content": msg.get('content', '')
                })
        
        # Add context and current query
        user_message = query
        if context:
            user_message = f"{context}\n\nQuestion: {query}"
        
        messages.append({"role": "user", "content": user_message})
        
        # Call OpenAI API
        try:
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
            
        except openai.RateLimitError as e:
            # Quota exceeded or rate limit hit
            print(f"OpenAI API quota error: {e}")
            error_msg = str(e)
            if "quota" in error_msg.lower() or "insufficient_quota" in error_msg.lower():
                raise Exception(
                    "OpenAI API quota exceeded. Please check your OpenAI account billing and add credits at "
                    "https://platform.openai.com/account/billing"
                )
            else:
                raise Exception("OpenAI API rate limit exceeded. Please try again in a moment.")
        
        except openai.AuthenticationError as e:
            # Invalid API key
            print(f"OpenAI API authentication error: {e}")
            raise Exception(
                "Invalid OpenAI API key. Please check your API key configuration in the .env file."
            )
        
        except openai.APIError as e:
            # Other OpenAI API errors
            print(f"OpenAI API error: {e}")
            raise Exception(f"OpenAI API error: {str(e)}")
            
        except Exception as e:
            # Unexpected errors
            print(f"Unexpected error: {e}")
            raise Exception(f"Failed to generate response: {str(e)}")
    
    def _generate_with_gemini(self, query, context, chat_history=None, has_documents=True):
        """Generate response using Google Gemini"""
        
        # Build system instruction
        if has_documents:
            system_instruction = (
                "You are a helpful AI assistant. Use the provided documents to answer the user's question. "
                "If the documents don't contain relevant information, you can provide a general answer "
                "but mention that it's not based on the provided documents."
            )
        else:
            system_instruction = (
                "You are a helpful AI assistant. No relevant documents were found for this query, "
                "so provide the best general answer you can based on your knowledge."
            )
        
        # Build the full prompt
        prompt_parts = [system_instruction, ""]
        
        # Add chat history if provided
        if chat_history:
            prompt_parts.append("Previous conversation:")
            for msg in chat_history[-5:]:  # Last 5 messages
                role = "User" if msg.get('role') == 'user' else "Assistant"
                prompt_parts.append(f"{role}: {msg.get('content', '')}")
            prompt_parts.append("")
        
        # Add context and current query
        if context:
            prompt_parts.append(context)
            prompt_parts.append("")
        
        prompt_parts.append(f"Question: {query}")
        
        full_prompt = "\n".join(prompt_parts)
        
        # Call Gemini API
        try:
            response = self.gemini_model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=500,
                )
            )
            
            return response.text
            
        except Exception as e:
            error_msg = str(e)
            print(f"Gemini API error: {e}")
            
            # Parse specific Gemini errors
            if "quota" in error_msg.lower() or "resource_exhausted" in error_msg.lower():
                raise Exception(
                    "Gemini API quota exceeded. Please check your API key or wait for quota reset at "
                    "https://aistudio.google.com/app/apikey"
                )
            elif "api_key" in error_msg.lower() or "authentication" in error_msg.lower():
                raise Exception(
                    "Invalid Gemini API key. Please check your API key configuration in the .env file. "
                    "Get a free API key at https://aistudio.google.com/app/apikey"
                )
            else:
                raise Exception(f"Gemini API error: {str(e)}")

    
    def _generate_fallback_response(self, query, retrieved_docs):
        """Generate a simple fallback response when OpenAI is not available"""
        if retrieved_docs:
            # Return content from most relevant document
            top_doc = retrieved_docs[0]
            return (
                f"Based on the document '{top_doc['title']}', here's what I found:\n\n"
                f"{top_doc['content'][:300]}...\n\n"
                f"(Note: This is a simplified response. For better answers, please configure OpenAI API key.)"
            )
        else:
            return (
                "I couldn't find any relevant documents to answer your question. "
                "Please try rephrasing your query or contact support for assistance. "
                "(Note: OpenAI API is not configured for advanced responses.)"
            )
