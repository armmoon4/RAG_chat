# 🆓 How to Get a FREE Google Gemini API Key

## Why Gemini?

Google's Gemini API offers a **generous FREE tier**:
- ✅ **15 requests per minute**
- ✅ **1,500 requests per day**
- ✅ **1 million tokens per month**
- ✅ **No credit card required!**

This is perfect for development and testing!

---

## 📝 Step-by-Step Guide

### **Step 1: Get Your Free API Key**

1. Visit: **https://aistudio.google.com/app/apikey**
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Click **"Create API key in new project"** (or select an existing project)
5. **Copy your API key** - it will look like: `AIzaSy...`

### **Step 2: Update Your .env File**

1. Open your `.env` file in the project root:
   ```
   d:\myPERSONAL\RAG_chat\.env
   ```

2. Add or update these lines:
   ```env
   AI_PROVIDER=gemini
   GEMINI_API_KEY=AIzaSy... # Paste your actual API key here
   ```

### **Step 3: Install the New Package**

```cmd
pip install google-generativeai
```

OR if using pipenv:
```cmd
python -m pipenv install google-generativeai
```

### **Step 4: Restart Your Server**

```cmd
python manage.py runserver
```

### **Step 5: Test It!**

Open `test_api.html` and try sending a chat message. It should work perfectly now! 🎉

---

## 🔄 Switching Between Providers

Your app now supports **both OpenAI and Gemini**. Just change the `.env` file:

### **Use Gemini (FREE):**
```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your-gemini-key-here
```

### **Use OpenAI (Paid):**
```env
AI_PROVIDER=openai
OPENAI_API_KEY=your-openai-key-here
```

No code changes needed - just update the `.env` file and restart the server!

---

## 📊 Comparison

| Feature | OpenAI GPT-3.5 | Google Gemini Pro |
|---------|----------------|-------------------|
| **Cost** | Paid ($0.002/1K tokens) | **FREE** |
| **Free Tier** | $5 credit (limited time) | **1M tokens/month** |
| **Requests/Day** | Depends on quota | **1,500** |
| **Quality** | Excellent | Excellent |
| **Best For** | Production | Development & Testing |

---

## ⚠️ Important Notes

1. **Gemini is the default**: The `.env.example` is already set to use Gemini
2. **Keep your API key secret**: Never commit it to git
3. **Rate limits**: Gemini free tier has daily limits, but they're generous
4. **No credit card**: Gemini doesn't require payment information for the free tier

---

## 🎯 Quick Commands

```cmd
# Install the package
pip install google-generativeai

# Run the server
python manage.py runserver

# Test with the HTML page
# Open: d:\myPERSONAL\RAG_chat\test_api.html
```

---

## 🚀 You're All Set!

Once you've added your Gemini API key, your chat endpoint will work perfectly with the **FREE Gemini API**! 

No more quota errors! 🎉
