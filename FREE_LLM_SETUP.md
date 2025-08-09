# Virtual Courtroom AI - Free LLM Setup Guide

## 🆓 Free LLM APIs Available

The Virtual Courtroom now supports **completely free** LLM APIs for realistic AI courtroom interactions!

### 🚀 Recommended: Groq API (FREE)
- **Why Groq?** Ultra-fast responses, generous free tier, no credit card required
- **Sign up:** https://console.groq.com/
- **Free tier:** Very generous limits
- **Setup time:** 2 minutes

**Quick Setup:**
1. Go to https://console.groq.com/
2. Sign up for free (no payment required)
3. Create an API key
4. Set environment variable:
   ```bash
   setx GROQ_API_KEY "your_actual_groq_key_here"
   ```
5. Restart your terminal
6. Run `python start.py` - you'll see "GROQ API (Free) - Ready!"

### 🤗 Alternative: Hugging Face (FREE)
- **Sign up:** https://huggingface.co/settings/tokens
- **Free tier:** 1,000 requests/month
- **Setup:**
   ```bash
   setx HUGGINGFACE_API_KEY "your_hf_token_here"
   ```

### 🌐 Alternative: Together AI (FREE)
- **Sign up:** https://api.together.xyz/
- **Free tier:** Free credits for new users
- **Setup:**
   ```bash
   setx TOGETHER_API_KEY "your_together_key_here"
   ```

## 🔧 Easy Setup Options

### Option 1: Automatic Setup Script
```bash
python setup_free_llm.py
```

### Option 2: Manual Environment Variables
```bash
# Windows
setx GROQ_API_KEY "your_key_here"

# Linux/Mac
export GROQ_API_KEY="your_key_here"
```

### Option 3: .env File
1. Copy `.env.example` to `.env`
2. Add your API keys to the `.env` file
3. The system will auto-detect them

## 🎯 What You Get with Free APIs

With free LLM APIs configured, you get:

- ✅ **Realistic AI Judge** - Makes proper legal rulings
- ✅ **Smart AI Prosecutor** - Argues cases professionally  
- ✅ **Clever AI Defense Attorney** - Challenges evidence effectively
- ✅ **Convincing AI Witnesses** - Provide realistic testimony
- ✅ **Dynamic Courtroom Interactions** - Full legal conversations
- ✅ **Context-Aware Responses** - Based on actual case files

## 🆚 Comparison: Free API vs Rule-Based

| Feature | Free API (Groq/HF/Together) | Rule-Based Fallback |
|---------|------------------------------|---------------------|
| Response Quality | 🟢 High-quality, contextual | 🟡 Basic templates |
| Courtroom Realism | 🟢 Very realistic dialogue | 🟡 Simple responses |
| Case Understanding | 🟢 Deep case analysis | 🟡 Basic case info |
| Adaptability | 🟢 Adapts to any case | 🟡 Limited scenarios |
| Setup Required | 🟡 2-minute API signup | 🟢 None |

## 🚀 Getting Started

1. **Get a free API key** (recommended: Groq)
2. **Set up the environment variable**
3. **Run the Virtual Courtroom:**
   ```bash
   python start.py
   ```
4. **Select option 1** (Unified Web Interface)
5. **Choose a case and your role**
6. **Start interacting with AI participants!**

## 🔍 Troubleshooting

### "No API keys found"
- Make sure you set the environment variable correctly
- Restart your terminal after setting environment variables
- Check the variable is set: `echo %GROQ_API_KEY%` (Windows) or `echo $GROQ_API_KEY` (Linux/Mac)

### "API error" 
- Check your internet connection
- Verify your API key is correct
- Make sure you haven't exceeded free tier limits

### Still having issues?
- Run `python setup_free_llm.py` for detailed setup instructions
- The system will automatically fall back to rule-based responses if APIs fail

## 💡 Why These APIs Are Great

1. **Groq**: Lightning-fast responses (often under 1 second)
2. **Hugging Face**: Great for experimentation, lots of models
3. **Together AI**: High-quality responses, good free tier
4. **All are free**: No payment required to get started

## 🏛️ Ready to Practice Law?

Once you have your free API set up, you can:
- Practice cross-examination with AI witnesses
- Argue cases against AI opposing counsel  
- Get rulings from an AI judge
- Work with multiple realistic case scenarios
- Experience full courtroom proceedings

**Start your legal training journey today with completely free AI!**
