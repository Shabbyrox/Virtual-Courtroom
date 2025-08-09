#!/usr/bin/env python3
"""
Virtual Courtroom CLI Interface
A command-line interface for interacting with the Virtual Courtroom AI system
"""

import argparse
import sys
import json
from pathlib import Path
from ai_courtroom import VirtualCourtroomAI

class VirtualCourtroomCLI:
    def __init__(self):
        self.courtroom_ai = VirtualCourtroomAI()
        self.loaded_cases = []
    
    def load_case(self, case_file_path: str):
        """Load a case file"""
        try:
            self.courtroom_ai.load_case_file(case_file_path)
            self.loaded_cases.append(case_file_path)
            print(f"✓ Loaded case file: {case_file_path}")
        except Exception as e:
            print(f"✗ Error loading case file {case_file_path}: {str(e)}")
    
    def load_multiple_cases(self, case_directory: str):
        """Load all JSON case files from a directory"""
        directory = Path(case_directory)
        if not directory.exists():
            print(f"✗ Directory not found: {case_directory}")
            return
        
        json_files = list(directory.glob("*.json"))
        if not json_files:
            print(f"✗ No JSON files found in: {case_directory}")
            return
        
        for json_file in json_files:
            self.load_case(str(json_file))
    
    def ask_question(self, question: str):
        """Ask a question to the Virtual Courtroom AI"""
        if not self.loaded_cases:
            print("✗ No case files loaded. Please load a case file first.")
            return
        
        print(f"\n🤔 Question: {question}")
        print("🔍 Searching case files...")
        
        result = self.courtroom_ai.ask_question(question, use_openai=False)
        
        print(f"\n💡 Answer:")
        print(result['response'])
        
        print(f"\n📚 Sources ({len(result['sources'])} found):")
        for i, source in enumerate(result['sources'], 1):
            case_name = Path(source['case_file']).stem
            print(f"  {i}. [{source['type']}] from {case_name}")
            print(f"     Preview: {source['text_preview']}")
        print()
    
    def interactive_mode(self):
        """Start interactive Q&A session"""
        print("\n" + "="*60)
        print("🏛️  VIRTUAL COURTROOM - Interactive Mode")
        print("="*60)
        print("Ask questions about the loaded case files.")
        print("Type 'quit', 'exit', or 'q' to exit.")
        print("Type 'cases' to see loaded case files.")
        print("Type 'help' for more commands.")
        print("-"*60)
        
        while True:
            try:
                question = input("\n❓ Your question: ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                elif question.lower() == 'cases':
                    self.show_loaded_cases()
                elif question.lower() == 'help':
                    self.show_help()
                elif question:
                    self.ask_question(question)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"✗ Error: {str(e)}")
    
    def show_loaded_cases(self):
        """Show currently loaded case files"""
        if not self.loaded_cases:
            print("📂 No case files loaded.")
        else:
            print(f"📂 Loaded case files ({len(self.loaded_cases)}):")
            for i, case in enumerate(self.loaded_cases, 1):
                print(f"  {i}. {Path(case).name}")
    
    def show_help(self):
        """Show help information"""
        print("""
🏛️  Virtual Courtroom CLI Help

Available commands:
  - Ask any question about the case (e.g., "What evidence was found?")
  - 'cases' - Show loaded case files
  - 'help' - Show this help message
  - 'quit' or 'exit' - Exit the program

Example questions:
  - "What are the charges against the defendant?"
  - "Who are the prosecution witnesses?"
  - "What does the defense argue?"
  - "Tell me about the evidence"
  - "What happened during cross-examination?"
        """)

def main():
    parser = argparse.ArgumentParser(description='Virtual Courtroom CLI')
    parser.add_argument('--case', '-c', help='Load a specific case file')
    parser.add_argument('--cases-dir', '-d', help='Load all JSON files from a directory')
    parser.add_argument('--question', '-q', help='Ask a single question and exit')
    parser.add_argument('--interactive', '-i', action='store_true', 
                       help='Start interactive mode (default if no question provided)')
    
    args = parser.parse_args()
    
    cli = VirtualCourtroomCLI()
    
    # Load case files
    if args.case:
        cli.load_case(args.case)
    elif args.cases_dir:
        cli.load_multiple_cases(args.cases_dir)
    else:
        # Try to load case_file.json from current directory by default
        if Path("case_file.json").exists():
            cli.load_case("case_file.json")
        else:
            print("⚠️  No case file specified. Use --case or --cases-dir to load case files.")
    
    # Handle single question or interactive mode
    if args.question:
        cli.ask_question(args.question)
    else:
        cli.interactive_mode()

if __name__ == "__main__":
    main()
