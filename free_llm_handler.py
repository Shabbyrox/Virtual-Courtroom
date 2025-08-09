"""
Free LLM API Handler for Virtual Courtroom
Supports multiple free LLM APIs with fallbacks
"""

import os
import json
import requests
from typing import Dict, List, Optional
import time
from pathlib import Path

# Try to load .env file if it exists
try:
    from dotenv import load_dotenv
    env_path = Path('.') / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print("✅ Loaded API keys from .env file")
except ImportError:
    print("💡 Install python-dotenv to use .env file: pip install python-dotenv")
except Exception as e:
    print(f"⚠️  Could not load .env file: {e}")

class FreeLLMHandler:
    def __init__(self):
        """Initialize with multiple free LLM API options"""
        self.providers = {
            'groq': {
                'api_key': os.getenv('GROQ_API_KEY'),
                'base_url': 'https://api.groq.com/openai/v1/chat/completions',
                'model': 'llama3-8b-8192',  # Free model with 8k context
                'max_tokens': 1000,
                'available': bool(os.getenv('GROQ_API_KEY'))
            },
            'huggingface': {
                'api_key': os.getenv('HUGGINGFACE_API_KEY'),
                'base_url': 'https://api-inference.huggingface.co/models/microsoft/DialoGPT-large',
                'model': 'microsoft/DialoGPT-large',
                'available': bool(os.getenv('HUGGINGFACE_API_KEY'))
            },
            'together': {
                'api_key': os.getenv('TOGETHER_API_KEY'),
                'base_url': 'https://api.together.xyz/v1/chat/completions',
                'model': 'meta-llama/Llama-2-7b-chat-hf',
                'available': bool(os.getenv('TOGETHER_API_KEY'))
            }
        }
        
        self.current_provider = self._get_available_provider()
        
    def _get_available_provider(self) -> Optional[str]:
        """Get the first available provider"""
        for provider, config in self.providers.items():
            if config['available']:
                print(f"✅ Using {provider.upper()} API for LLM responses")
                return provider
        
        print("⚠️  No free LLM API keys found. Using fallback responses.")
        print("💡 To get free API access:")
        print("   • Groq: https://console.groq.com/ (Very generous free tier)")
        print("   • Hugging Face: https://huggingface.co/settings/tokens")
        print("   • Together AI: https://api.together.xyz/")
        return None
    
    def generate_response(self, prompt: str, system_prompt: str = "", max_tokens: int = 500) -> str:
        """Generate response using available free LLM API"""
        
        if not self.current_provider:
            return self._fallback_response(prompt)
        
        try:
            if self.current_provider == 'groq':
                return self._groq_request(prompt, system_prompt, max_tokens)
            elif self.current_provider == 'huggingface':
                return self._huggingface_request(prompt, max_tokens)
            elif self.current_provider == 'together':
                return self._together_request(prompt, system_prompt, max_tokens)
        except Exception as e:
            print(f"❌ Error with {self.current_provider}: {e}")
            return self._fallback_response(prompt)
    
    def _groq_request(self, prompt: str, system_prompt: str, max_tokens: int) -> str:
        """Make request to Groq API (very fast and generous free tier)"""
        config = self.providers['groq']
        
        headers = {
            'Authorization': f'Bearer {config["api_key"]}',
            'Content-Type': 'application/json'
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        data = {
            'model': config['model'],
            'messages': messages,
            'max_tokens': min(max_tokens, config['max_tokens']),
            'temperature': 0.3,
            'stream': False
        }
        
        response = requests.post(config['base_url'], headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content'].strip()
        else:
            raise Exception(f"Groq API error: {response.status_code} - {response.text}")
    
    def _huggingface_request(self, prompt: str, max_tokens: int) -> str:
        """Make request to Hugging Face Inference API"""
        config = self.providers['huggingface']
        
        headers = {
            'Authorization': f'Bearer {config["api_key"]}',
            'Content-Type': 'application/json'
        }
        
        # For Hugging Face, we need to format the prompt properly
        data = {
            'inputs': prompt[:1000],  # Limit input length
            'parameters': {
                'max_new_tokens': min(max_tokens, 250),
                'temperature': 0.3,
                'do_sample': True,
                'return_full_text': False
            }
        }
        
        response = requests.post(config['base_url'], headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', '').strip()
            else:
                return str(result).strip()
        else:
            raise Exception(f"Hugging Face API error: {response.status_code} - {response.text}")
    
    def _together_request(self, prompt: str, system_prompt: str, max_tokens: int) -> str:
        """Make request to Together AI API"""
        config = self.providers['together']
        
        headers = {
            'Authorization': f'Bearer {config["api_key"]}',
            'Content-Type': 'application/json'
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        data = {
            'model': config['model'],
            'messages': messages,
            'max_tokens': min(max_tokens, 512),
            'temperature': 0.3
        }
        
        response = requests.post(config['base_url'], headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content'].strip()
        else:
            raise Exception(f"Together AI error: {response.status_code} - {response.text}")
    
    def _fallback_response(self, prompt: str) -> str:
        """Fallback response when no API is available"""
        lower_prompt = prompt.lower()
        
        if "opening statement" in lower_prompt:
            if "prosecution" in lower_prompt:
                return "Your Honor, the prosecution will prove beyond reasonable doubt that the defendant committed the charged offense through clear evidence and witness testimony."
            else:
                return "Your Honor, the defense will show that the prosecution's case lacks sufficient evidence and raises reasonable doubt about my client's guilt."
        
        if "judge" in lower_prompt or "ruling" in lower_prompt:
            return "The court has reviewed the matter. Counsel should proceed according to proper legal procedure. The court will rule based on the evidence presented."
        
        if "witness" in lower_prompt:
            return "I can only testify to what I personally observed and experienced regarding this case."
        
        if "evidence" in lower_prompt:
            return "The evidence should be evaluated carefully for its relevance and reliability in establishing the facts of this case."
        
        return "I understand your question. Based on the case information available, I will provide my professional legal opinion within my role in these proceedings."
    
    def test_connection(self) -> Dict[str, bool]:
        """Test connection to all available APIs"""
        results = {}
        
        for provider, config in self.providers.items():
            if not config['available']:
                results[provider] = False
                continue
                
            try:
                test_response = self.generate_response("Hello", "You are a helpful assistant.")
                results[provider] = bool(test_response and len(test_response) > 0)
            except:
                results[provider] = False
        
        return results

def setup_free_api_keys():
    """Helper function to guide users in setting up free API keys"""
    print("\n🔑 Setting up Free LLM API Keys:")
    print("="*50)
    
    print("\n1. 🚀 GROQ (RECOMMENDED - Very fast and generous free tier)")
    print("   • Go to: https://console.groq.com/")
    print("   • Sign up for free account")
    print("   • Create API key")
    print("   • Set environment variable: GROQ_API_KEY=your_key_here")
    
    print("\n2. 🤗 Hugging Face (Good free tier)")
    print("   • Go to: https://huggingface.co/settings/tokens")
    print("   • Create free account")
    print("   • Generate new token")
    print("   • Set environment variable: HUGGINGFACE_API_KEY=your_token_here")
    
    print("\n3. 🌐 Together AI (Free credits)")
    print("   • Go to: https://api.together.xyz/")
    print("   • Sign up for free account")
    print("   • Get API key")
    print("   • Set environment variable: TOGETHER_API_KEY=your_key_here")
    
    print("\n💡 To set environment variables on Windows:")
    print("   setx GROQ_API_KEY \"your_actual_key_here\"")
    print("   (Then restart your terminal)")
    
    print("\n💡 Or create a .env file in your project folder:")
    print("   GROQ_API_KEY=your_actual_key_here")

if __name__ == "__main__":
    # Test the free LLM handler
    setup_free_api_keys()
    
    handler = FreeLLMHandler()
    if handler.current_provider:
        print(f"\n✅ Testing {handler.current_provider.upper()} API...")
        test_response = handler.generate_response(
            "You are a judge. Say 'Court is in session' in a formal way.",
            "You are an experienced judge in a criminal court."
        )
        print(f"Test response: {test_response}")
    else:
        print("\n⚠️  No API keys configured. Will use fallback responses.")
        test_response = handler.generate_response("opening statement prosecution")
        print(f"Fallback response: {test_response}")
