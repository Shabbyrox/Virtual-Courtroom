"""
Setup script for Free LLM APIs
Run this to set up free API keys for the Virtual Courtroom
"""

import os
import sys
from free_llm_handler import FreeLLMHandler, setup_free_api_keys

def main():
    print("🏛️  Virtual Courtroom - Free LLM Setup")
    print("="*50)
    
    # Check current status
    handler = FreeLLMHandler()
    
    if handler.current_provider:
        print(f"✅ You already have {handler.current_provider.upper()} API configured!")
        print("🚀 Your Virtual Courtroom is ready to use with AI responses.")
        
        # Test the API
        print("\n🧪 Testing API connection...")
        test_response = handler.generate_response(
            "Say 'The court is now in session' in a formal judicial manner.",
            "You are an experienced judge."
        )
        print(f"✅ Test response: {test_response}")
        
    else:
        print("❌ No free LLM API keys found.")
        print("🔧 Let's set up free API access for better AI responses!")
        
        setup_free_api_keys()
        
        print("\n" + "="*50)
        print("🎯 QUICK START - Get Groq API Key (RECOMMENDED)")
        print("="*50)
        print("1. Go to: https://console.groq.com/")
        print("2. Sign up for FREE (no credit card required)")
        print("3. Create an API key")
        print("4. Run this command:")
        print("   setx GROQ_API_KEY \"your_actual_key_here\"")
        print("5. Restart your terminal and run the Virtual Courtroom again")
        
        print("\n💡 Groq is RECOMMENDED because:")
        print("   • Completely free")
        print("   • Very fast responses")
        print("   • Generous rate limits")
        print("   • Works great for courtroom dialogue")
    
    print("\n🏛️  To start the Virtual Courtroom:")
    print("   python start.py")
    print("   Then select option 1 (Unified Web Interface)")

if __name__ == "__main__":
    main()
