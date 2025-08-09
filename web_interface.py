from flask import Flask, render_template, request, jsonify
import json
import glob
from pathlib import Path
from ai_courtroom import VirtualCourtroomAI

app = Flask(__name__)

# Initialize the Virtual Courtroom AI globally
courtroom_ai = VirtualCourtroomAI()

# Get all available case files
def get_available_cases():
    """Get all available case files in the directory"""
    case_files = glob.glob("case_*.json")
    cases = []
    print(f"Found {len(case_files)} case files: {case_files}")
    
    for case_file in case_files:
        try:
            with open(case_file, 'r') as f:
                case_data = json.load(f)
                
                # Extract case type safely
                case_type = case_data.get('case_type', 'General Case')
                if not case_type or case_type == 'General Case':
                    # Try to get from charges
                    charges = case_data.get('charges', [])
                    if charges and len(charges) > 0:
                        first_charge = charges[0]
                        case_type = (first_charge.get('charge') or 
                                   first_charge.get('description') or 
                                   'General Case')
                
                case_info = {
                    'filename': case_file,
                    'title': case_data.get('case_title', 'Unknown Case'),
                    'case_number': case_data.get('case_number', 'N/A'),
                    'case_type': case_type,
                    'summary': case_data.get('case_summary', 'No summary available'),
                    'parties': case_data.get('parties', {})
                }
                
                print(f"Loaded case: {case_info['title']} - {case_info['case_type']}")
                cases.append(case_info)
                
        except Exception as e:
            print(f"Error reading case file {case_file}: {e}")
    
    print(f"Successfully loaded {len(cases)} cases")
    return cases

# Store current session state
session_state = {
    'current_case': None,
    'current_role': None,
    'available_cases': get_available_cases()
}

@app.route('/favicon.ico')
def favicon():
    return ('', 204)

# --------------------
# Automatic, judge-led trial flow state and helpers
# --------------------

# Initialize auto flow state
session_state['auto'] = {
    'enabled': True,
    'phase': 'pre-trial',
    'current_speaker': 'judge',
    'user_role': None,
    'awaiting_user': False,
    'expect': None,  # user_opening, user_direct_choose, user_direct_q, user_cross_q, user_closing
    'active_witness': None,
    'pro_idx': 0,
    'def_idx': 0
}

def _auto_reset_for_case():
    session_state['auto'].update({
        'phase': 'pre-trial',
        'current_speaker': 'judge',
        'user_role': session_state.get('current_role'),
        'awaiting_user': False,
        'expect': None,
        'active_witness': None,
        'pro_idx': 0,
        'def_idx': 0
    })

def _set_phase(phase: str):
    session_state['auto']['phase'] = phase
    if hasattr(courtroom_ai, 'start_trial_phase'):
        courtroom_ai.start_trial_phase(phase)

def _get_witness_lists():
    summary = courtroom_ai.get_case_summary()
    pros = summary.get('witnesses', {}).get('prosecution', [])
    defs = summary.get('witnesses', {}).get('defense', [])
    # Ensure victims (if any) are prioritized first in prosecution list
    def sort_with_victim_first(names: list[str]) -> list[str]:
        # We do not have roles here, but if name appears in current_case with role Victim, prioritize
        case = courtroom_ai.current_case or {}
        w_group = case.get('witnesses', {})
        pro_full = w_group.get('prosecution') or w_group.get('prosecution_witnesses') or []
        victim_names = set()
        for w in pro_full:
            try:
                if isinstance(w, dict) and str(w.get('role','')).lower().strip() == 'victim':
                    victim_names.add(w.get('name'))
            except Exception:
                pass
        return sorted(names, key=lambda n: (0 if n in victim_names else 1, n))

    pros = sort_with_victim_first(pros)
    return pros, defs

@app.route('/api/auto_init', methods=['POST'])
def auto_init():
    """Start automatic, judge-led flow: judge opens, then hand to user or AI per order"""
    try:
        if not session_state['current_case'] or not session_state['current_role']:
            return jsonify({'error': 'Select a case and role first'}), 400

        _auto_reset_for_case()
        _set_phase('opening')
        auto = session_state['auto']
        auto['user_role'] = session_state['current_role']

        messages = []
        # Judge opening
        judge_intro = courtroom_ai.ask_question(
            "Open court with criminal trial remarks, state the case title and charges, and outline trial phases and order.",
            role='judge', use_openai=False
        )
        messages.append({'speaker': 'judge', 'text': judge_intro['response']})

        # Opening order: prosecution then defense
        auto['current_speaker'] = 'prosecution'
        if auto['user_role'] == 'prosecution':
            auto['awaiting_user'] = True
            auto['expect'] = 'user_opening'
            return jsonify({'success': True, 'messages': messages, 'awaiting_user': True, 'prompt': 'Your opening statement (Prosecution)'})
        else:
            # AI prosecution opening
            pros_open = courtroom_ai.ask_question(
                "Present your opening statement to the jury outlining the prosecution's case.",
                role='prosecution', use_openai=False
            )
            messages.append({'speaker': 'prosecution', 'text': pros_open['response']})
            auto['current_speaker'] = 'defense'
            if auto['user_role'] == 'defense':
                auto['awaiting_user'] = True
                auto['expect'] = 'user_opening'
                return jsonify({'success': True, 'messages': messages, 'awaiting_user': True, 'prompt': 'Your opening statement (Defense)'})
            else:
                # Fallback
                return jsonify({'success': True, 'messages': messages, 'awaiting_user': False})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user_say', methods=['POST'])
def user_say():
    """Handle user's speaking turn (opening for now) and then proceed automatically to judge instruction for examination."""
    try:
        data = request.get_json()
        text = (data.get('text') or '').strip()
        action = (data.get('action') or '').strip()
        chosen_witness = (data.get('witness') or '').strip()
        if not text:
            # Allow actions without free text (e.g., call witness)
            if not action and not chosen_witness:
                return jsonify({'error': 'No text provided'}), 400
        if not session_state['current_case'] or not session_state['current_role']:
            return jsonify({'error': 'No case/role selected'}), 400

        auto = session_state['auto']
        user_role = auto['user_role'] or session_state['current_role']
        phase = auto['phase']
        messages = []

        if phase == 'opening' and auto.get('expect') == 'user_opening':
            # Do not echo user's opening back as AI; UI already shows user's message

            # If prosecution just spoke and defense is AI, generate defense opening
            if user_role == 'prosecution':
                def_open = courtroom_ai.ask_question(
                    f"Defense counsel, respond directly to the prosecution's opening: '{text}'. "
                    f"Briefly preview your key themes and the main weakness you see in the State's case.",
                    role='defense', use_openai=False
                )
                messages.append({'speaker': 'defense', 'text': def_open['response']})

            # Move to examination and judge invites witness calling
            _set_phase('examination')
            judge_invite = courtroom_ai.ask_question(
                "Opening statements are concluded. Explain direct and cross-examination and invite counsel to call the first witness.",
                role='judge', use_openai=False
            )
            messages.append({'speaker': 'judge', 'text': judge_invite['response']})

            auto['awaiting_user'] = False
            auto['expect'] = None
            return jsonify({'success': True, 'messages': messages, 'awaiting_user': False})

        # Examination flow: user calls and questions witnesses, or cross-examines
        if phase == 'examination':
            # If expecting witness selection, accept either "call: Name" or plain name
            if auto.get('expect') == 'user_direct_choose':
                w = chosen_witness or text
                if text.lower().startswith('call:'):
                    w = text[5:].strip()
                if not w:
                    return jsonify({'error': 'Provide a witness name (e.g., call: Mr. Sanjay Verma)'}), 400
                auto['active_witness'] = w
                auto['expect'] = 'user_direct_q'
                messages.append({'speaker': 'judge', 'text': f"{user_role.capitalize()} calls {w}. You may proceed with direct examination."})
                return jsonify({'success': True, 'messages': messages, 'awaiting_user': True, 'prompt': f'Direct question to {w}'})

            # If expecting user's direct question to their witness
            if auto.get('expect') == 'user_direct_q' and auto.get('active_witness'):
                w = auto['active_witness']
                # Direct exam answer must be grounded in the user's question
                res = courtroom_ai.examine_witness(w, text, user_role)
                messages.append({'speaker': 'witness', 'text': res['witness_response']['response']})
                # Only add witness response, not opposing counsel yet - let auto_next handle that
                auto['awaiting_user'] = False
                auto['expect'] = 'pending_opposing_response'
                auto['current_speaker'] = 'defense' if user_role == 'prosecution' else 'prosecution'
                auto['pending_opposing_text'] = res['opposing_counsel']['response']
                return jsonify({'success': True, 'messages': messages, 'awaiting_user': False})

            # If expecting user's cross-examination
            if auto.get('expect') == 'user_cross_q' and auto.get('active_witness'):
                w = auto['active_witness']
                # Cross exam answer must reflect the user's cross question
                res = courtroom_ai.examine_witness(w, text, user_role)
                messages.append({'speaker': 'witness', 'text': res['witness_response']['response']})
                # Only add witness response, let auto_next handle opposing counsel reaction
                auto['awaiting_user'] = False
                auto['expect'] = 'pending_opposing_response'
                auto['current_speaker'] = 'defense' if user_role == 'prosecution' else 'prosecution'
                auto['pending_opposing_text'] = res['opposing_counsel']['response']
                auto['active_witness'] = None  # Cross-exam done
                return jsonify({'success': True, 'messages': messages, 'awaiting_user': False})

        # Fallback (rare): treat as argument and get short, role-appropriate reactions
        short_state_react = courtroom_ai.ask_question(
            f"React concisely (1-2 sentences) to counsel's statement: '{text}'. Focus on what you will do next procedurally.",
            role=('defense' if user_role == 'prosecution' else 'prosecution'), use_openai=False
        )
        messages.append({'speaker': ('defense' if user_role == 'prosecution' else 'prosecution'), 'text': short_state_react['response']})
        judge_note = courtroom_ai.ask_question(
            "Acknowledge the exchange in one sentence and indicate the next step (e.g., call witness, proceed to cross).",
            role='judge', use_openai=False
        )
        messages.append({'speaker': 'judge', 'text': judge_note['response']})
        return jsonify({'success': True, 'messages': messages, 'awaiting_user': False})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auto_next', methods=['POST'])
def auto_next():
    """Advance automatic flow until it's user's turn or phase changes."""
    try:
        auto = session_state['auto']
        user_role = auto.get('user_role') or session_state.get('current_role')
        phase = auto.get('phase', 'pre-trial')
        messages = []

        # Opening: if defense AI needs to speak, do so, then move to examination
        if phase == 'opening' and auto.get('current_speaker') == 'defense' and user_role == 'prosecution':
            def_open = courtroom_ai.ask_question(
                "Present your opening statement to the jury outlining the defense strategy.",
                role='defense', use_openai=False
            )
            messages.append({'speaker': 'defense', 'text': def_open['response']})
            # Transition to examination
            _set_phase('examination')
            auto['current_speaker'] = 'prosecution'
            judge_invite = courtroom_ai.ask_question(
                "Opening statements are concluded. Explain direct and cross-examination and invite counsel to call the first witness.",
                role='judge', use_openai=False
            )
            messages.append({'speaker': 'judge', 'text': judge_invite['response']})

        # Handle pending opposing counsel response first
        if auto.get('expect') == 'pending_opposing_response':
            if auto.get('pending_opposing_text'):
                messages.append({'speaker': 'opposing', 'text': auto['pending_opposing_text']})
                auto['pending_opposing_text'] = None
                auto['expect'] = None
                return jsonify({'success': True, 'messages': messages, 'awaiting_user': False})

        # Examination: if it's AI side's turn, call next witness automatically
        if auto.get('phase') == 'examination':
            pros, defs = _get_witness_lists()
            side = auto.get('current_speaker', 'prosecution')
            # If it's user's side, prompt them to call
            if side == user_role:
                auto['awaiting_user'] = True
                auto['expect'] = 'user_direct_choose'
                prompt = 'Call a witness: type "call: [Name]" or just the name.'
                return jsonify({'success': True, 'messages': messages, 'awaiting_user': True, 'prompt': prompt})

            # AI side
            pool = pros if side == 'prosecution' else defs
            idx_key = 'pro_idx' if side == 'prosecution' else 'def_idx'
            idx = auto.get(idx_key, 0)
            if idx < len(pool):
                w = pool[idx]
                # AI direct examination of its witness
                res = courtroom_ai.examine_witness(w, "Please provide your direct testimony summarizing what you know in this case.", side)
                messages.append({'speaker': 'judge', 'text': f"{side.capitalize()} calls {w}."})
                messages.append({'speaker': 'witness', 'text': res['witness_response']['response']})
                auto[idx_key] = idx + 1
                auto['active_witness'] = w
                # User cross-examines next
                auto['awaiting_user'] = True
                auto['expect'] = 'user_cross_q'
                auto['current_speaker'] = user_role
                return jsonify({'success': True, 'messages': messages, 'awaiting_user': True, 'prompt': f'Cross-examine {w}'})
            else:
                # No more witnesses on AI side, switch to user side (handled next call)
                auto['current_speaker'] = user_role
                auto['awaiting_user'] = True
                auto['expect'] = 'user_direct_choose'
                return jsonify({'success': True, 'messages': messages, 'awaiting_user': True, 'prompt': 'Call your next witness'})

        # Default: no pending actions; not awaiting user
        return jsonify({'success': True, 'messages': messages, 'awaiting_user': False})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/')
def index():
    """Main page with case selection"""
    return render_template('index.html', cases=session_state['available_cases'])

@app.route('/api/select_case', methods=['POST'])
def select_case():
    """API endpoint to select a case"""
    try:
        data = request.get_json()
        case_filename = data.get('case_file', '').strip()
        user_role = data.get('role', '').strip()
        
        if not case_filename or not user_role:
            return jsonify({'error': 'Case file and role are required'}), 400
        
        if not Path(case_filename).exists():
            return jsonify({'error': f'Case file not found: {case_filename}'}), 404
        
        # Load the case file
        courtroom_ai.load_case_file(case_filename)
        
        # Update session state
        session_state['current_case'] = case_filename
        session_state['current_role'] = user_role
        
        # Get case details
        with open(case_filename, 'r') as f:
            case_data = json.load(f)
        
        return jsonify({
            'success': True,
            'message': f'Selected case: {case_data.get("case_title", "Unknown")}',
            'case_data': case_data,
            'role': user_role
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_cases', methods=['GET'])
def get_cases():
    """API endpoint to get all available cases"""
    return jsonify({
        'cases': session_state['available_cases'],
        'current_case': session_state['current_case'],
        'current_role': session_state['current_role']
    })

@app.route('/api/get_case_details', methods=['POST'])
def get_case_details():
    """API endpoint to get detailed case information"""
    try:
        data = request.get_json()
        case_filename = data.get('case_file', session_state['current_case'])
        
        if not case_filename:
            return jsonify({'error': 'No case file specified'}), 400
            
        if not Path(case_filename).exists():
            return jsonify({'error': f'Case file not found: {case_filename}'}), 404
        
        with open(case_filename, 'r') as f:
            case_data = json.load(f)
            
        return jsonify({
            'success': True,
            'case_data': case_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ask', methods=['POST'])
def ask_question():
    """API endpoint to ask questions with role-based responses"""
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        role = data.get('role', session_state['current_role'] or 'general')
        phase = data.get('phase', 'pre-trial')
        ai_participant = data.get('ai_participant', 'judge')  # Which AI to talk to
        
        if not question:
            return jsonify({'error': 'No question provided'}), 400
        
        if not session_state['current_case']:
            return jsonify({'error': 'No case selected. Please select a case first.'}), 400
        
        # Map frontend roles to backend roles
        role_mapping = {
            'general': 'judge',
            'judge': 'judge',
            'prosecution': 'prosecution', 
            'defense': 'defense',
            'witness': 'witness_prosecution'
        }
        
        backend_role = role_mapping.get(role, 'judge')
        
        # Set trial phase in the AI system
        if hasattr(courtroom_ai, 'start_trial_phase'):
            courtroom_ai.start_trial_phase(phase)
        
        # Create context-aware question based on AI participant and role
        contextual_question = f"[{ai_participant.upper()}] {question}"
        if ai_participant != 'judge':
            contextual_question = f"As the {ai_participant}, respond to: {question}"
        
        # Get response from AI with role-specific context
        result = courtroom_ai.ask_question(contextual_question, role=backend_role, use_openai=False)
        
        # Add AI participant context to response
        ai_context = {
            'judge': '👨‍⚖️ **JUDGE**',
            'prosecution_lawyer': '👩‍💼 **PROSECUTOR**',
            'defense_lawyer': '👨‍💼 **DEFENSE ATTORNEY**',
            'prosecution_witness': '👤 **PROSECUTION WITNESS**',
            'defense_witness': '👤 **DEFENSE WITNESS**'
        }
        
        response_prefix = ai_context.get(ai_participant, '🤖 **AI PARTICIPANT**')
        enhanced_response = f"{response_prefix}: {result['response']}"
        
        return jsonify({
            'success': True,
            'question': question,
            'answer': enhanced_response,
            'sources': result['sources'],
            'role': role,
            'phase': phase,
            'ai_participant': ai_participant,
            'case': session_state['current_case']
        })
        
    except Exception as e:
        print(f"Error in ask_question: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/cases', methods=['GET'])
def get_loaded_cases():
    """API endpoint to get loaded case information (legacy endpoint)"""
    return jsonify({
        'loaded_cases': [session_state['current_case']] if session_state['current_case'] else [],
        'total_chunks': len(courtroom_ai.chunks) if hasattr(courtroom_ai, 'chunks') else 0,
        'current_case': session_state['current_case'],
        'current_role': session_state['current_role']
    })

@app.route('/api/simulate_courtroom', methods=['POST'])
def simulate_courtroom():
    """API endpoint to simulate full courtroom interactions"""
    try:
        data = request.get_json()
        simulation_type = data.get('type', 'opening_statements')
        user_role = data.get('role', session_state['current_role'])
        
        if not session_state['current_case']:
            return jsonify({'error': 'No case selected'}), 400
            
        simulations = {
            'opening_statements': {
                'prosecution': "Present your opening statement to the jury, outlining the key evidence against the defendant.",
                'defense': "Present your opening statement defending your client and highlighting reasonable doubt.",
                'judge': "Observe the opening statements and provide guidance on courtroom procedure."
            },
            'witness_examination': {
                'prosecution': "Examine the key prosecution witness. Ask direct examination questions.",
                'defense': "Cross-examine the prosecution witness. Challenge their testimony.",
                'judge': "Oversee the witness examination and rule on any objections."
            },
            'closing_arguments': {
                'prosecution': "Present your closing argument, summarizing the evidence for conviction.",
                'defense': "Present your closing argument, emphasizing reasonable doubt and client innocence.",
                'judge': "Prepare jury instructions after hearing closing arguments."
            }
        }
        
        if simulation_type not in simulations:
            return jsonify({'error': 'Invalid simulation type'}), 400
            
        question = simulations[simulation_type].get(user_role, simulations[simulation_type]['judge'])
        
        # Get AI response
        result = courtroom_ai.ask_question(question, role=user_role, use_openai=False)
        
        return jsonify({
            'success': True,
            'simulation_type': simulation_type,
            'role': user_role,
            'response': result['response'],
            'sources': result['sources']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/load_case', methods=['POST'])
def load_case():
    """API endpoint to load additional case files"""
    try:
        data = request.get_json()
        case_file = data.get('case_file', '').strip()
        
        if not case_file:
            return jsonify({'error': 'No case file specified'}), 400
        
        if not Path(case_file).exists():
            return jsonify({'error': f'Case file not found: {case_file}'}), 404
        
        courtroom_ai.load_case_file(case_file)
        
        return jsonify({
            'success': True,
            'message': f'Loaded case file: {case_file}',
            'loaded_cases': courtroom_ai.case_files
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🏛️  Starting Virtual Courtroom Web Interface...")
    print("📁 Web interface will be available at: http://localhost:5000")
    print(f"📋 Found {len(session_state['available_cases'])} case files:")
    for case in session_state['available_cases']:
        print(f"   - {case['title']} ({case['filename']})")
    app.run(debug=True, port=5000)
