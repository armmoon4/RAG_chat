# Quick Start Guide

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Database Setup

Due to a Keras 3 compatibility issue with Transformers, run these commands **separately** with the environment variable set:

### Windows (PowerShell):
```powershell
$env:TRANSFORMERS_NO_TF='1'
python manage.py makemigrations
python manage.py migrate
python manage.py index_documents
```

### Unix/Linux/Mac:
```bash
export TRANSFORMERS_NO_TF=1
python manage.py makemigrations
python manage.py migrate
python manage.py index_documents
```

## OR Use the Setup Script

### Windows:
```bash
.\setup.bat
```

### Unix/Linux/Mac:
```bash
chmod +x setup.sh
./setup.sh
```

## Running the Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`

## Configuration

Before running, copy `.env.example` to `.env` and configure your AI provider:

### **Option 1: Google Gemini (FREE - Recommended)**
```
AI_PROVIDER=gemini
GEMINI_API_KEY=your-gemini-key-here
```
Get your FREE API key at: https://aistudio.google.com/app/apikey

See [GEMINI_SETUP.md](GEMINI_SETUP.md) for detailed instructions.

### **Option 2: OpenAI (Paid)**
```
AI_PROVIDER=openai
OPENAI_API_KEY=your-openai-key-here
```


## Documentation

- See [README.md](README.md) for complete documentation
- Import [POSTMAN_COLLECTION.json](POSTMAN_COLLECTION.json) into Postman for API testing

## Troubleshooting

If you encounter the Keras 3 error, the environment variable fix in `settings.py` will handle it during runtime. The error only appears during migrations but doesn't affect the application.
