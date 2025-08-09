#!/usr/bin/env python3
"""
Quick Demo of Virtual Courtroom AI System
Tests all major features with the sample case
"""

from ai_courtroom import VirtualCourtroomAI
import json

def main():
    print("🏛️  Virtual Courtroom AI - Quick Demo")
    print("=" * 50)
    
    # Initialize the system
    print("\n🔧 Initializing Virtual Courtroom AI...")
    courtroom = VirtualCourtroomAI()
    
    # Load case file
    print("📁 Loading case file...")
    try:
        courtroom.load_case_file("case_file.json")
        print("✅ Case file loaded successfully!")
    except Exception as e:
        print(f"❌ Error loading case file: {e}")
        return
    
    # Show case summary
    print("\n📋 Case Summary:")
    case_summary = courtroom.get_case_summary()
    print(f"Case: {case_summary['case_summary']}")
    print(f"Charges: {len(case_summary['charges'])}")
    print(f"Evidence items: {case_summary['evidence_items']}")
    print(f"Witnesses: {len(case_summary['witnesses']['prosecution'])} prosecution, {len(case_summary['witnesses']['defense'])} defense")
    
    # Demo different AI roles
    print("\n" + "=" * 50)
    print("🎭 AI ROLE DEMONSTRATIONS")
    print("=" * 50)
    
    # Judge
    print("\n👨‍⚖️ JUDGE:")
    judge_response = courtroom.ask_question(
        "What are the main charges in this case?", 
        role="judge", 
        use_openai=False
    )
    print(judge_response['response'])
    
    # Prosecution
    print("\n👩‍💼 PROSECUTOR:")
    prosecution_response = courtroom.ask_question(
        "What evidence supports the charges against the defendant?", 
        role="prosecution", 
        use_openai=False
    )
    print(prosecution_response['response'])
    
    # Defense
    print("\n👨‍💼 DEFENSE ATTORNEY:")
    defense_response = courtroom.ask_question(
        "What are the weaknesses in the prosecution's case?", 
        role="defense", 
        use_openai=False
    )
    print(defense_response['response'])
    
    # Witness examination demo
    print("\n" + "=" * 50)
    print("👤 WITNESS EXAMINATION DEMO")
    print("=" * 50)
    
    witnesses = case_summary['witnesses']['prosecution']
    if witnesses:
        witness_name = witnesses[0]
        print(f"\n🔍 Examining witness: {witness_name}")
        
        witness_exam = courtroom.examine_witness(
            witness_name,
            "Please describe what you witnessed",
            "prosecution"
        )
        
        print(f"Q: {witness_exam['question']}")
        print(f"A: {witness_exam['witness_response']['response']}")
    
    # Courtroom interaction simulation
    print("\n" + "=" * 50)
    print("🎬 COURTROOM INTERACTION SIMULATION")
    print("=" * 50)
    
    print("\n🗣️ Defense Argument: 'The fingerprint evidence is unreliable'")
    interaction = courtroom.simulate_courtroom_interaction(
        "The fingerprint evidence is unreliable and could have been planted",
        "defense"
    )
    
    print("\n👩‍💼 PROSECUTION RESPONSE:")
    print(interaction['ai_responses']['prosecution']['response'])
    
    print("\n👨‍⚖️ JUDGE RULING:")
    print(interaction['ai_responses']['judge']['response'])
    
    # Trial phases demo
    print("\n" + "=" * 50)
    print("⚖️ TRIAL PHASES DEMO")
    print("=" * 50)
    
    phases = ["opening", "examination", "closing", "verdict"]
    for phase in phases:
        result = courtroom.start_trial_phase(phase)
        print(f"📋 {result}")
    
    print("\n🎯 Demo completed successfully!")
    print("\nNext steps:")
    print("1. Run 'python courtroom_simulation.py' for interactive CLI")
    print("2. Run 'python web_interface.py' for web interface")
    print("3. Run 'python start.py' for the full launcher")
    print("\n🏛️ Thank you for trying Virtual Courtroom AI!")

if __name__ == "__main__":
    main()
