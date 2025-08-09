#!/usr/bin/env python3
"""
Enhanced Command Line Interface for Virtual Courtroom AI
Simulates full courtroom proceedings with AI Judge, Lawyers, and Witnesses
"""

from ai_courtroom import VirtualCourtroomAI
import sys
import os

def print_header():
    print("=" * 80)
    print("🏛️  VIRTUAL COURTROOM AI - IMMERSIVE SIMULATION")
    print("=" * 80)
    print("Welcome to the Virtual Mock-Courtroom!")
    print("Experience realistic courtroom proceedings with AI Judge, Lawyers, and Witnesses.")
    print("Type 'help' for commands or 'quit' to exit.")
    print()

def print_help():
    print("\n📋 AVAILABLE COMMANDS:")
    print("BASIC INTERACTION:")
    print("  ask <question>           - Ask a general question about the case")
    print("  load <file>              - Load a case file")
    print("  cases                    - Show loaded case files")
    print("  summary                  - Show comprehensive case summary")
    print()
    print("COURTROOM SIMULATION:")
    print("  role <judge/prosecution/defense/witness>  - Ask question as specific role")
    print("  simulate <your_argument> - Simulate courtroom interaction")
    print("  examine <witness_name>   - Start witness examination")
    print("  phase <phase_name>       - Set trial phase (pre-trial/opening/examination/closing/verdict)")
    print("  objection <reason>       - Make an objection")
    print()
    print("TRIAL PHASES:")
    print("  opening                  - Begin opening statements")
    print("  direct                   - Direct examination phase")
    print("  cross                    - Cross-examination phase") 
    print("  closing                  - Closing arguments")
    print("  verdict                  - Final verdict phase")
    print()
    print("OTHER:")
    print("  help                     - Show this help message")
    print("  quit                     - Exit the program")
    print()

def simulate_opening_statements(courtroom_ai):
    """Simulate opening statements from both sides"""
    print("\n" + "="*60)
    print("📋 OPENING STATEMENTS")
    print("="*60)
    
    # Prosecution opening
    print("\n👩‍💼 PROSECUTION OPENING STATEMENT:")
    prosecution_opening = courtroom_ai.ask_question(
        "Present your opening statement to the jury outlining the prosecution's case",
        role="prosecution"
    )
    print(f"{prosecution_opening['response']}\n")
    
    # Defense opening
    print("👨‍💼 DEFENSE OPENING STATEMENT:")
    defense_opening = courtroom_ai.ask_question(
        "Present your opening statement to the jury outlining the defense strategy",
        role="defense"
    )
    print(f"{defense_opening['response']}\n")
    
    # Judge response
    print("👨‍⚖️ JUDGE:")
    judge_response = courtroom_ai.ask_question(
        "Address the jury after both opening statements and explain the trial process",
        role="judge"
    )
    print(f"{judge_response['response']}\n")

def simulate_witness_examination(courtroom_ai, witness_name):
    """Simulate comprehensive witness examination"""
    print(f"\n" + "="*60)
    print(f"👤 EXAMINING WITNESS: {witness_name}")
    print("="*60)
    
    # Check if witness exists in case
    case_summary = courtroom_ai.get_case_summary()
    all_witnesses = case_summary.get('witnesses', {}).get('prosecution', []) + case_summary.get('witnesses', {}).get('defense', [])
    
    if witness_name not in all_witnesses:
        print(f"❌ Witness '{witness_name}' not found in case file.")
        print(f"Available witnesses: {', '.join(all_witnesses)}")
        return
    
    # Direct examination
    print(f"\n🔍 DIRECT EXAMINATION of {witness_name}:")
    direct_exam = courtroom_ai.examine_witness(
        witness_name, 
        "Please tell the court what you witnessed regarding this case",
        "prosecution"
    )
    print(f"Q: {direct_exam['question']}")
    print(f"A: {direct_exam['witness_response']['response']}\n")
    
    # Cross examination
    print(f"⚔️ CROSS-EXAMINATION of {witness_name}:")
    cross_exam = courtroom_ai.examine_witness(
        witness_name,
        "Isn't it true that your testimony could be mistaken or biased?",
        "defense"
    )
    print(f"Q: {cross_exam['question']}")
    print(f"A: {cross_exam['witness_response']['response']}\n")
    
    # Judge instructions
    judge_instruction = courtroom_ai.ask_question(
        f"Provide jury instructions regarding the testimony of {witness_name}",
        role="judge"
    )
    print(f"👨‍⚖️ JUDGE: {judge_instruction['response']}\n")

def main():
    # Initialize the AI courtroom
    courtroom_ai = VirtualCourtroomAI()
    
    print_header()
    
    # Try to load default case file
    if os.path.exists("case_file.json"):
        try:
            courtroom_ai.load_case_file("case_file.json")
            print("✅ Loaded default case file: case_file.json")
            case_summary = courtroom_ai.get_case_summary()
            print(f"📋 Case: {case_summary['case_summary'][:100]}...")
            print(f"⚖️ Charges: {len(case_summary['charges'])} charges")
            print(f"👥 Witnesses: {len(case_summary['witnesses']['prosecution'])} prosecution, {len(case_summary['witnesses']['defense'])} defense\n")
        except Exception as e:
            print(f"❌ Error loading default case file: {e}\n")
    else:
        print("⚠️  No default case file found. Use 'load <filename>' to load a case.\n")
    
    # Main interaction loop
    while True:
        try:
            user_input = input("🏛️  Courtroom > ").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Thank you for participating in the Virtual Courtroom!")
                break
                
            elif user_input.lower() == 'help':
                print_help()
                
            elif user_input.lower() == 'cases':
                if courtroom_ai.case_files:
                    print(f"\n📁 Loaded case files: {', '.join(courtroom_ai.case_files)}")
                    case_summary = courtroom_ai.get_case_summary()
                    print(f"📊 Total evidence chunks: {case_summary['total_chunks']}")
                    print(f"📋 Current phase: {case_summary['session_state']['phase']}\n")
                else:
                    print("\n❌ No case files loaded.\n")
                    
            elif user_input.lower() == 'summary':
                case_summary = courtroom_ai.get_case_summary()
                if 'error' not in case_summary:
                    print("\n📋 COMPREHENSIVE CASE SUMMARY:")
                    print(f"Case: {case_summary['case_summary']}")
                    print(f"\n⚖️ CHARGES:")
                    for i, charge in enumerate(case_summary['charges'], 1):
                        print(f"  {i}. {charge['section']}: {charge['description']}")
                    print(f"\n👥 WITNESSES:")
                    print(f"  Prosecution: {', '.join(case_summary['witnesses']['prosecution'])}")
                    print(f"  Defense: {', '.join(case_summary['witnesses']['defense'])}")
                    print(f"\n📊 EVIDENCE ITEMS: {case_summary['evidence_items']}")
                    print(f"🎯 TRIAL PHASE: {case_summary['session_state']['phase']}\n")
                else:
                    print("\n❌ No case data loaded.\n")
                    
            elif user_input.lower().startswith('load '):
                filename = user_input[5:].strip()
                try:
                    courtroom_ai.load_case_file(filename)
                    print(f"✅ Successfully loaded: {filename}\n")
                except Exception as e:
                    print(f"❌ Error loading {filename}: {e}\n")
                    
            elif user_input.lower().startswith('role '):
                parts = user_input[5:].strip().split(' ', 1)
                if len(parts) < 2:
                    print("❌ Usage: role <judge/prosecution/defense/witness> <question>\n")
                    continue
                    
                role = parts[0].lower()
                question = parts[1]
                
                valid_roles = ['judge', 'prosecution', 'defense', 'witness_prosecution', 'witness_defense']
                if role not in valid_roles:
                    print(f"❌ Invalid role. Valid roles: {', '.join(valid_roles)}\n")
                    continue
                
                print(f"\n🎭 Acting as {role.upper()}:")
                print(f"Question: {question}")
                print("💭 Generating response...")
                
                result = courtroom_ai.ask_question(question, role=role, use_openai=False)
                
                persona = courtroom_ai.ai_personas.get(role, {})
                role_emoji = {"judge": "👨‍⚖️", "prosecution": "👩‍💼", "defense": "👨‍💼"}.get(role, "👤")
                
                print(f"\n{role_emoji} {persona.get('role', role.upper())}:")
                print(f"{result['response']}\n")
                
            elif user_input.lower().startswith('simulate '):
                argument = user_input[9:].strip()
                if not argument:
                    print("❌ Please provide an argument to simulate.\n")
                    continue
                
                print(f"\n🎬 SIMULATING COURTROOM INTERACTION")
                print(f"Your argument: {argument}")
                print("💭 Generating AI responses...\n")
                
                # Assume user is defense, get prosecution and judge responses
                interaction = courtroom_ai.simulate_courtroom_interaction(argument, "defense")
                
                print("👩‍💼 PROSECUTION RESPONSE:")
                print(f"{interaction['ai_responses']['prosecution']['response']}\n")
                
                print("👨‍⚖️ JUDGE RULING:")
                print(f"{interaction['ai_responses']['judge']['response']}\n")
                
            elif user_input.lower().startswith('examine '):
                witness_name = user_input[8:].strip()
                if not witness_name:
                    print("❌ Please specify a witness name.\n")
                    continue
                
                simulate_witness_examination(courtroom_ai, witness_name)
                
            elif user_input.lower().startswith('phase '):
                phase = user_input[6:].strip()
                result = courtroom_ai.start_trial_phase(phase)
                print(f"\n⚖️ {result}\n")
                
            elif user_input.lower() == 'opening':
                courtroom_ai.start_trial_phase("opening")
                simulate_opening_statements(courtroom_ai)
                
            elif user_input.lower() in ['direct', 'cross', 'closing', 'verdict']:
                courtroom_ai.start_trial_phase(user_input.lower())
                print(f"\n⚖️ Trial phase set to: {user_input.lower()}")
                print("Use 'examine <witness>' for witness examination or 'ask <question>' to proceed.\n")
                
            elif user_input.lower().startswith('ask '):
                question = user_input[4:].strip()
                if not question:
                    print("❌ Please provide a question after 'ask'.\n")
                    continue
                    
                print(f"\n🤔 Question: {question}")
                print("💭 Analyzing case files...")
                
                result = courtroom_ai.ask_question(question, use_openai=False)
                
                print(f"\n🤖 Legal AI Assistant:")
                print(f"{result['response']}\n")
                
                if result['sources']:
                    print("📚 Case File Sources:")
                    for i, source in enumerate(result['sources'], 1):
                        witness_info = f" - {source['witness']}" if 'witness' in source else ""
                        print(f"  {i}. [{source['type']}]{witness_info} {source['text_preview']}")
                    print()
                    
            else:
                # Treat as direct question to judge
                print(f"\n🤔 Question to the Court: {user_input}")
                print("💭 Judge considering...")
                
                result = courtroom_ai.ask_question(user_input, role="judge", use_openai=False)
                
                print(f"\n👨‍⚖️ JUDGE:")
                print(f"{result['response']}\n")
                
                if result['sources']:
                    print("📚 Legal Basis:")
                    for i, source in enumerate(result['sources'], 1):
                        print(f"  {i}. [{source['type']}] {source['text_preview']}")
                    print()
                
        except KeyboardInterrupt:
            print("\n\n👋 Court is adjourned!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")

if __name__ == "__main__":
    main()
