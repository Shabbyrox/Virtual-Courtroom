#!/usr/bin/env python3
"""
Virtual Courtroom Startup Script
Quick launcher for different interfaces of the Virtual Courtroom system
"""

import sys
import subprocess
import os
from pathlib import Path

def print_banner():
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                  🏛️  VIRTUAL COURTROOM AI 🏛️                   ║
    ║              Immersive Legal Training Simulation             ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

def check_requirements():
    """Check if required packages are installed"""
    required_packages = {
        'sentence-transformers': 'sentence_transformers',
        'faiss-cpu': 'faiss', 
        'numpy': 'numpy',
        'flask': 'flask',
        'openai': 'openai'
    }
    
    missing_packages = []
    for package_name, import_name in required_packages.items():
        try:
            __import__(import_name)
        except ImportError:
            missing_packages.append(package_name)
    
    if missing_packages:
        print(f"❌ Missing required packages: {', '.join(missing_packages)}")
        print("💡 Run: pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed")
    return True

def check_case_file():
    """Check if case file exists"""
    if Path("case_file.json").exists():
        print("✅ Default case file found: case_file.json")
        return True
    else:
        print("⚠️  No default case file found")
        print("💡 Make sure case_file.json exists in the current directory")
        return False

def main():
    print_banner()
    
    print("🔍 Checking system requirements...")
    requirements_ok = check_requirements()
    case_file_ok = check_case_file()
    
    if not requirements_ok:
        print("\n❌ Cannot start - missing requirements")
        sys.exit(1)
    
    # Check for free LLM API keys
    try:
        from free_llm_handler import FreeLLMHandler
        llm_handler = FreeLLMHandler()
        if llm_handler.current_provider:
            print(f"🤖 AI System: {llm_handler.current_provider.upper()} API (Free) - Ready!")
        else:
            print("🤖 AI System: Rule-based fallback (No API keys)")
            print("💡 For better AI responses, run: python setup_free_llm.py")
    except ImportError:
        print("🤖 AI System: Basic responses available")
    
    print("\n🚀 Choose your Virtual Courtroom experience:")
    print("1. 🌐 Unified Web Interface (Complete Simulation - RECOMMENDED)")
    print("2. 🖥️  Enhanced Command Line Interface (Full Simulation)")
    print("3. 🔧 Simple CLI (Basic Q&A)")
    print("4. 📊 Test Retrieval System")
    print("5. 🧪 Demo AI Courtroom")
    print("6. 🔑 Setup Free LLM APIs (Better AI responses)")
    print("7. ❌ Exit")
    
    while True:
        try:
            choice = input("\n🏛️  Select option (1-7): ").strip()
            
            if choice == '1':
                print("\n🌐 Starting Unified Web Interface...")
                print("💡 This interface provides:")
                print("   • Case selection from multiple available cases")
                print("   • Role selection (Defense/Prosecution Lawyer, Judge)")
                print("   • Full interaction with all AI participants")
                print("   • Complete courtroom simulation")
                print("   • Case file viewing and analysis")
                print("🌐 Open http://localhost:5000 in your browser")
                subprocess.run([sys.executable, "web_interface.py"])
                break
                
            elif choice == '2':
                print("\n🚀 Starting Enhanced Command Line Interface...")
                print("💡 Type 'help' for commands, 'opening' to start trial simulation")
                subprocess.run([sys.executable, "courtroom_simulation.py"])
                break
                
            elif choice == '3':
                print("\n🔧 Starting Simple CLI...")
                subprocess.run([sys.executable, "cli_interface.py"])
                break
                
            elif choice == '4':
                print("\n📊 Testing Retrieval System...")
                subprocess.run([sys.executable, "retrieval.py"])
                break
                
            elif choice == '5':
                print("\n🧪 Running AI Courtroom Demo...")
                subprocess.run([sys.executable, "ai_courtroom.py"])
                break
                
            elif choice == '6':
                print("\n🔑 Setting up Free LLM APIs...")
                subprocess.run([sys.executable, "setup_free_llm.py"])
                break
                
            elif choice == '7':
                print("👋 Thank you for using Virtual Courtroom AI!")
                break
                
            else:
                print("❌ Invalid choice. Please select 1-7.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
