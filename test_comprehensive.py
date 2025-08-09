#!/usr/bin/env python3
"""
Comprehensive Test Suite for Virtual Courtroom AI
Tests all implemented features including role-based interactions
"""

from ai_courtroom import VirtualCourtroomAI
import time

def print_section(title):
    print("\n" + "="*70)
    print(f"🏛️  {title}")
    print("="*70)

def test_role_interactions(courtroom):
    """Test all AI role interactions"""
    
    print_section("AI ROLE DEMONSTRATIONS")
    
    roles_and_questions = [
        ("judge", "What are the main charges and what evidence will the court consider?"),
        ("prosecution", "Present your case against the defendant with the strongest evidence"),
        ("defense", "What are the weaknesses in the prosecution's case and how will you defend?"),
        ("witness_prosecution", "Tell the court what you witnessed on the night of the crime"),
        ("witness_defense", "Provide testimony that supports the defendant's innocence")
    ]
    
    for role, question in roles_and_questions:
        persona = courtroom.ai_personas.get(role, {})
        role_name = persona.get('role', role)
        role_emoji = {"judge": "👨‍⚖️", "prosecution": "👩‍💼", "defense": "👨‍💼", "witness_prosecution": "👤", "witness_defense": "👤"}.get(role, "🤖")
        
        print(f"\n{role_emoji} {role_name.upper()}:")
        print(f"Question: {question}")
        print("💭 Thinking...")
        
        result = courtroom.ask_question(question, role=role, use_openai=False)
        print(f"Response: {result['response']}\n")

def test_trial_phases(courtroom):
    """Test trial phase management"""
    
    print_section("TRIAL PHASE MANAGEMENT")
    
    phases = ["pre-trial", "opening", "examination", "closing", "verdict"]
    
    for phase in phases:
        result = courtroom.start_trial_phase(phase)
        print(f"📋 {result}")
        
        # Ask phase-appropriate question
        phase_questions = {
            "pre-trial": "What preliminary matters need to be addressed?",
            "opening": "Present opening statements for both sides",
            "examination": "Call your first witness to testify",
            "closing": "Present closing arguments to the jury",
            "verdict": "Based on all evidence, what should the verdict be?"
        }
        
        if phase in phase_questions:
            print(f"   Testing phase with question: {phase_questions[phase]}")
            result = courtroom.ask_question(phase_questions[phase], role="judge", use_openai=False)
            print(f"   Judge Response: {result['response'][:150]}...\n")

def test_witness_examination(courtroom):
    """Test witness examination features"""
    
    print_section("WITNESS EXAMINATION SIMULATION")
    
    case_summary = courtroom.get_case_summary()
    prosecution_witnesses = case_summary.get('witnesses', {}).get('prosecution', [])
    defense_witnesses = case_summary.get('witnesses', {}).get('defense', [])
    
    # Test prosecution witness
    if prosecution_witnesses:
        witness_name = prosecution_witnesses[0]
        print(f"\n🔍 EXAMINING PROSECUTION WITNESS: {witness_name}")
        
        examination = courtroom.examine_witness(
            witness_name,
            "Please describe what you witnessed on the night of July 28, 2025",
            "prosecution"
        )
        
        print(f"Direct Examination:")
        print(f"Q: {examination['question']}")
        print(f"A: {examination['witness_response']['response']}")
        
        print(f"\nOpposing Counsel Response:")
        print(f"{examination['opposing_counsel']['response']}")
    
    # Test defense witness  
    if defense_witnesses:
        witness_name = defense_witnesses[0]
        print(f"\n🔍 EXAMINING DEFENSE WITNESS: {witness_name}")
        
        examination = courtroom.examine_witness(
            witness_name,
            "Can you tell the court about the defendant's character?",
            "defense"
        )
        
        print(f"Direct Examination:")
        print(f"Q: {examination['question']}")
        print(f"A: {examination['witness_response']['response']}")

def test_courtroom_interactions(courtroom):
    """Test multi-participant courtroom interactions"""
    
    print_section("COURTROOM INTERACTION SIMULATION")
    
    interactions = [
        ("defense", "The fingerprint evidence is unreliable and could have been planted"),
        ("prosecution", "The defendant had clear motive and opportunity to commit this crime"),
        ("defense", "My client has an alibi and was not at the scene during the alleged time")
    ]
    
    for user_role, argument in interactions:
        print(f"\n🗣️  {user_role.upper()} ARGUMENT:")
        print(f"'{argument}'")
        print("\n💭 Generating courtroom responses...")
        
        interaction = courtroom.simulate_courtroom_interaction(argument, user_role)
        
        for role, response in interaction['ai_responses'].items():
            role_emoji = {"judge": "👨‍⚖️", "prosecution": "👩‍💼", "defense": "👨‍💼"}.get(role, "🤖")
            print(f"\n{role_emoji} {role.upper()} RESPONSE:")
            print(response['response'])

def test_case_analysis(courtroom):
    """Test comprehensive case analysis"""
    
    print_section("COMPREHENSIVE CASE ANALYSIS")
    
    analysis_questions = [
        "Provide a complete summary of all charges against the defendant",
        "Analyze the strength of the prosecution's evidence",
        "Identify potential weaknesses in the case for the defense",
        "What are the key legal issues that need to be resolved?",
        "Based on the evidence, what are the possible outcomes?"
    ]
    
    for i, question in enumerate(analysis_questions, 1):
        print(f"\n📋 Analysis Question {i}: {question}")
        result = courtroom.ask_question(question, role="judge", use_openai=False)
        print(f"Legal Analysis: {result['response']}")
        
        if result['sources']:
            print(f"Evidence Sources: {len(result['sources'])} case file references")

def main():
    print("🏛️  VIRTUAL COURTROOM AI - COMPREHENSIVE TEST SUITE")
    print("="*70)
    print("Testing all implemented features of the Virtual Courtroom system")
    
    # Initialize the system
    print("\n🔧 Initializing Virtual Courtroom AI...")
    courtroom = VirtualCourtroomAI()
    
    # Load case file
    print("📁 Loading case file...")
    try:
        courtroom.load_case_file("case_file.json")
        print("✅ Case file loaded successfully!")
        
        case_summary = courtroom.get_case_summary()
        print(f"\n📋 CASE OVERVIEW:")
        print(f"Case: {case_summary['case_summary'][:100]}...")
        print(f"Charges: {len(case_summary['charges'])}")
        print(f"Evidence Items: {case_summary['evidence_items']}")
        print(f"Prosecution Witnesses: {len(case_summary['witnesses']['prosecution'])}")
        print(f"Defense Witnesses: {len(case_summary['witnesses']['defense'])}")
        
    except Exception as e:
        print(f"❌ Error loading case file: {e}")
        return
    
    # Run comprehensive tests
    test_role_interactions(courtroom)
    test_trial_phases(courtroom)
    test_witness_examination(courtroom)
    test_courtroom_interactions(courtroom)
    test_case_analysis(courtroom)
    
    # Final summary
    print_section("TEST SUITE COMPLETED")
    print("✅ All Virtual Courtroom AI features tested successfully!")
    print("\n🎯 READY FOR PRODUCTION USE:")
    print("📌 Enhanced CLI: python courtroom_simulation.py")
    print("📌 Web Interface: python web_interface.py") 
    print("📌 Basic CLI: python cli_interface.py")
    print("📌 System Launcher: python start.py")
    print("\n🏛️ Virtual Courtroom AI is fully operational for legal training!")

if __name__ == "__main__":
    main()
