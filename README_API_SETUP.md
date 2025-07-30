# AI Data Tools - API Setup Guide

## For Local Deployment

To run the AI Data Tools with full AI-powered features locally, you'll need API keys from AI service providers.

### Required API Keys

#### Option 1: DeepSeek API (Recommended)
1. Sign up at [DeepSeek Platform](https://platform.deepseek.com/)
2. Generate an API key
3. Add to environment variables:
   ```bash
   export DEEPSEEK_API_KEY="your_deepseek_api_key_here"
   ```

#### Option 2: OpenAI API (Alternative)
1. Sign up at [OpenAI Platform](https://platform.openai.com/)
2. Generate an API key
3. Add to environment variables:
   ```bash
   export OPENAI_API_KEY="your_openai_api_key_here"
   ```

### Environment Setup

#### Method 1: Environment Variables
```bash
# Add to your .bashrc, .zshrc, or .env file
export DEEPSEEK_API_KEY="your_key_here"
export OPENAI_API_KEY="your_key_here"
```

#### Method 2: Django Settings
Edit `ai_data_tools/settings.py`:
```python
DEEPSEEK_API_KEY = "your_deepseek_api_key_here"
OPENAI_API_KEY = "your_openai_api_key_here"
```

### What Works Without API Keys

The system includes intelligent fallbacks that work without API keys:

**Data Janitor:**
- ✅ Data quality analysis and scoring
- ✅ Rule-based cleaning recommendations
- ✅ Missing data detection and handling
- ✅ Duplicate detection and removal
- ✅ Python code generation
- ❌ Advanced AI-powered insights

### What Requires API Keys

**Enhanced AI Features:**
- Advanced data cleaning strategies
- Context-aware recommendations
- Domain-specific suggestions
- Natural language explanations
- Custom cleaning workflows

### Testing API Connection

Run this Python script to test your API setup:

```python
import os
import requests

# Test DeepSeek API
deepseek_key = os.getenv('DEEPSEEK_API_KEY')
if deepseek_key:
    response = requests.post(
        'https://api.deepseek.com/v1/chat/completions',
        headers={'Authorization': f'Bearer {deepseek_key}'},
        json={
            'model': 'deepseek-chat',
            'messages': [{'role': 'user', 'content': 'Hello'}],
            'max_tokens': 10
        }
    )
    print(f"DeepSeek API Status: {response.status_code}")
else:
    print("DeepSeek API key not found")
```

### Cost Considerations

**DeepSeek API:**
- Very cost-effective
- Good performance for data analysis tasks
- Typically $0.14 per 1M input tokens

**OpenAI API:**
- Higher cost but premium quality
- GPT-4 recommended for best results
- Typically $3-30 per 1M tokens depending on model

### Development vs Production

**Development (Current):**
- Uses rule-based fallbacks
- Works without API keys
- Good for testing and development

**Production (With API Keys):**
- Full AI-powered recommendations
- Advanced data insights
- Better user experience
- Requires API costs

## Next Steps

1. Choose your AI provider (DeepSeek recommended for cost)
2. Sign up and get API keys
3. Set environment variables
4. Restart the Django server
5. Test with the Data Janitor tool

The system will automatically detect available API keys and use AI features when available, falling back to rule-based recommendations otherwise.