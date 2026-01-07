#!/bin/bash
echo "Setting up AI Chatbot Backend..."
echo ""

# Set environment variable to disable TensorFlow  
export TRANSFORMERS_NO_TF=1

echo "Running database migrations..."
python manage.py makemigrations
python manage.py migrate

echo ""
echo "Indexing sample documents..."
python manage.py index_documents

echo ""
echo "Setup complete!"
echo ""
echo "To run the server:"
echo "python manage.py runserver"
