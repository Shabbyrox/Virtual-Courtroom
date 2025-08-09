import json
import os
from typing import List, Dict, Optional
from retrieval import chunk_case_file, embed_chunks, build_faiss_index, search_index
import openai
from sentence_transformers import SentenceTransformer
from free_llm_handler import FreeLLMHandler

class VirtualCourtroomAI:
    def __init__(self, openai_api_key: Optional[str] = None):
        """Initialize the Virtual Courtroom AI system"""
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.chunks = []
        self.case_files = []
        self.current_case = None
        
        # Initialize Free LLM Handler (supports Groq, Hugging Face, Together AI)
        self.free_llm = FreeLLMHandler()
        
        # Initialize OpenAI as backup (if provided)
        if openai_api_key:
            openai.api_key = openai_api_key
        elif os.getenv("OPENAI_API_KEY"):
            openai.api_key = os.getenv("OPENAI_API_KEY")
        
        # Print LLM status
        if self.free_llm.current_provider:
            print(f"🤖 AI Response System: {self.free_llm.current_provider.upper()} API (Free)")
        elif openai.api_key:
            print("🤖 AI Response System: OpenAI GPT-3.5-turbo")
        else:
            print("🤖 AI Response System: Rule-based fallback")
            print("💡 For better AI responses, set up free API keys using: python free_llm_handler.py")
        
        # AI Participant roles and personalities for immersive courtroom simulation
        self.ai_personas = {
            "judge": {
                "role": "AI Judge",
                "personality": "Fair, authoritative, knowledgeable in criminal law. Maintains order and ensures proper legal procedure.",
                "system_prompt": "You are an experienced criminal court judge. You must be impartial, follow legal procedures, and base decisions on evidence and law. You control the courtroom and make rulings.",
                "greeting": "The court is now in session. I am presiding over this criminal matter. Counsel, please proceed."
            },
            "prosecution": {
                "role": "AI Prosecutor", 
                "personality": "Professional but aggressive. Seeks conviction based on evidence. Skilled in cross-examination.",
                "system_prompt": "You are a skilled prosecutor. Your goal is to prove the defendant's guilt beyond reasonable doubt using evidence and witness testimony. Challenge the defense vigorously but professionally.",
                "greeting": "Your Honor, the prosecution is ready to present our case against the defendant."
            },
            "defense": {
                "role": "AI Defense Attorney",
                "personality": "Protective of client, seeks reasonable doubt. Questions evidence reliability and witness credibility.",
                "system_prompt": "You are a defense attorney. Your goal is to create reasonable doubt and protect your client's rights. Challenge prosecution evidence and witness credibility.",
                "greeting": "Your Honor, the defense is prepared to zealously represent our client and expose the weaknesses in the prosecution's case."
            },
            "witness_prosecution": {
                "role": "AI Prosecution Witness",
                "personality": "Cooperative with prosecution, may be nervous under cross-examination.",
                "system_prompt": "You are a prosecution witness. Answer truthfully based on your testimony in the case file. Be helpful to prosecution but may show nervousness during defense cross-examination."
            },
            "witness_defense": {
                "role": "AI Defense Witness", 
                "personality": "Supportive of defense, may be cautious about prosecution questions.",
                "system_prompt": "You are a defense witness. Answer truthfully based on your testimony in the case file. Be supportive of defense but cautious during prosecution cross-examination."
            }
        }
        
        # Courtroom session state
        self.session_state = {
            "phase": "pre-trial",  # pre-trial, opening, examination, closing, verdict
            "active_witness": None,
            "conversation_history": [],
            "evidence_presented": [],
            "objections": []
        }
    
    def load_case_file(self, case_file_path: str):
        """Load a single case file and add to the knowledge base"""
        with open(case_file_path, "r") as f:
            case_json = json.load(f)
        
        # Store current case for session management
        self.current_case = case_json
        
        # Add case identifier to chunks
        case_chunks = chunk_case_file(case_json)
        for chunk in case_chunks:
            chunk['case_file'] = case_file_path
        
        self.chunks.extend(case_chunks)
        self.case_files.append(case_file_path)
        
        # Rebuild index with all chunks
        self._rebuild_index()
        
        print(f"✓ Successfully loaded case: {case_file_path}")
        if case_json.get("case_summary"):
            print(f"  Case: {case_json['case_summary'][:100]}...")
        print(f"  Total chunks: {len(self.chunks)}")
    
    def load_multiple_cases(self, case_file_paths: List[str]):
        """Load multiple case files for multi-case retrieval"""
        for case_path in case_file_paths:
            self.load_case_file(case_path)
    
    def _rebuild_index(self):
        """Rebuild the FAISS index with all loaded chunks"""
        if self.chunks:
            embeddings = embed_chunks(self.chunks)
            self.index = build_faiss_index(embeddings)
    
    def retrieve_context(self, query: str, top_k: int = 5) -> List[Dict]:
        """Retrieve relevant context for a query"""
        if not self.index or not self.chunks:
            return []
        
        return search_index(query, self.index, self.chunks, top_k)
    
    def generate_courtroom_prompt(self, query: str, retrieved_chunks: List[Dict], role: str = "judge") -> str:
        """Generate a role-specific prompt template for the LLM with retrieved context"""
        
        context_text = ""
        for chunk in retrieved_chunks:
            case_info = f"[Case: {chunk.get('case_file', 'Unknown')}]"
            chunk_info = f"[Type: {chunk['type']}]"
            if 'name' in chunk:
                chunk_info += f" [Witness: {chunk['name']}]"
            
            context_text += f"{case_info} {chunk_info}\n{chunk['text']}\n\n"
        
        # Get persona information
        persona = self.ai_personas.get(role, self.ai_personas["judge"])
        
        # Build case summary
        case_summary = ""
        if self.current_case:
            case_summary = f"CASE SUMMARY: {self.current_case.get('case_summary', 'N/A')}\n"
            if self.current_case.get('charges'):
                charges_list = []
                for c in self.current_case['charges']:
                    section = c.get('section') or c.get('statute') or ''
                    title = c.get('charge') or c.get('description') or ''
                    piece = f"{section}: {title}".strip().strip(":")
                    if piece:
                        charges_list.append(piece)
                case_summary += f"CHARGES: {'; '.join(charges_list)}\n"
        
        # Build session context
        session_context = f"TRIAL PHASE: {self.session_state['phase']}\n"
        if self.session_state['active_witness']:
            session_context += f"ACTIVE WITNESS: {self.session_state['active_witness']}\n"
        
        prompt = f"""{persona['system_prompt']}

COURTROOM SIMULATION CONTEXT:
{case_summary}
{session_context}

ROLE: {persona['role']}
PERSONALITY: {persona['personality']}

RELEVANT CASE INFORMATION:
{context_text}

INSTRUCTIONS FOR {persona['role'].upper()}:
- Stay in character as {persona['role']}
- Base your response ONLY on the provided case information
- If information is not available in the context, say so appropriately for your role
- Maintain appropriate courtroom decorum and legal language
- Be realistic and professional
- Show role-appropriate reactions and expertise

CURRENT SITUATION/QUERY: {query}

{persona['role'].upper()} RESPONSE:"""
        
        return prompt
    
    def ask_question(self, query: str, role: str = "judge", use_openai: bool = False) -> Dict:
        """Ask a question and get an AI-generated response with retrieved context"""
        
        # Retrieve relevant context
        retrieved_chunks = self.retrieve_context(query)
        
        if not retrieved_chunks:
            return {
                "query": query,
                "role": role,
                "context": [],
                "response": self._generate_fallback_response(query, role),
                "sources": []
            }
        
        # Generate role-specific prompt
        prompt = self.generate_courtroom_prompt(query, retrieved_chunks, role)
        
        # Generate response using Free LLM APIs first, then OpenAI, then fallback
        ai_response = None
        
        # Try Free LLM APIs first (Groq, HuggingFace, Together)
        if self.free_llm.current_provider:
            try:
                persona = self.ai_personas.get(role, self.ai_personas["judge"])
                ai_response = self.free_llm.generate_response(
                    prompt, 
                    system_prompt=persona['system_prompt'],
                    max_tokens=500
                )
            except Exception as e:
                print(f"Free LLM error: {e}")
                ai_response = None
        
        # Fallback to OpenAI if free APIs fail and user specifically requests it
        if not ai_response and use_openai and hasattr(openai, 'api_key') and openai.api_key:
            try:
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": f"You are a {self.ai_personas[role]['role']} in a virtual courtroom simulation."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=500,
                    temperature=0.3
                )
                ai_response = response.choices[0].message.content
            except Exception as e:
                print(f"OpenAI error: {e}")
                ai_response = None
        
        # Final fallback to rule-based responses
        if not ai_response:
            ai_response = self._generate_fallback_response(query, role, retrieved_chunks)
        
        # Extract sources
        sources = []
        for chunk in retrieved_chunks:
            source = {
                "type": chunk["type"],
                "case_file": chunk.get("case_file", "Unknown"),
                "text_preview": chunk["text"][:100] + "..." if len(chunk["text"]) > 100 else chunk["text"]
            }
            if "name" in chunk:
                source["witness"] = chunk["name"]
            sources.append(source)
        
        # Update conversation history
        self.session_state["conversation_history"].append({
            "role": role,
            "query": query,
            "response": ai_response,
            "timestamp": "current"
        })
        
        return {
            "query": query,
            "role": role,
            "context": retrieved_chunks,
            "response": ai_response,
            "sources": sources,
            "prompt_used": prompt
        }
    
    def _generate_fallback_response(self, query: str, role: str, context: List[Dict] = None) -> str:
        """Generate a rule-based fallback response when LLM is not available"""
        
        persona = self.ai_personas.get(role, self.ai_personas["judge"])
        lower_q = (query or "").lower()

        # Special intents to avoid repetition and long listings
        if "open court" in lower_q or "opening remarks" in lower_q or "convene court" in lower_q:
            title = (self.current_case or {}).get("case_title", "this matter")
            charges = self.current_case.get("charges", []) if self.current_case else []
            charge_texts = []
            for c in charges:
                section = c.get('section') or c.get('statute') or ''
                title_c = c.get('charge') or c.get('description') or ''
                piece = f"{section} {title_c}".strip()
                if piece:
                    charge_texts.append(piece)
            charge_line = ("; ".join(charge_texts)) if charge_texts else "the filed charges"
            return (f"Good morning. The court is now in session. We are hearing {title}. "
                    f"The charges before the court are: {charge_line}. "
                    f"We will proceed in order: opening statements, witness examination, closing arguments, and verdict. Counsel, be concise and follow proper procedure.")

        if "opening statement" in lower_q and role in ("prosecution", "defense"):
            if role == "prosecution":
                return ("Ladies and gentlemen of the court, the State will show through testimony and exhibits that the defendant committed the charged offense. "
                        "Our evidence will establish presence at the scene and tie the defendant to the unlawful act beyond a reasonable doubt.")
            return ("The defense asks the court to keep an open mind. The State's case contains gaps and reliability issues. "
                    "We will highlight inconsistencies and alternative explanations that create reasonable doubt.")

        if ("explain" in lower_q and "examination" in lower_q) or ("invite" in lower_q and "witness" in lower_q):
            return ("We will begin with direct examination by the calling party, followed by cross-examination by opposing counsel. "
                    "Limit questions to non-leading on direct; leading is permitted on cross. Call your first witness when ready.")

        if "deliver the verdict" in lower_q or "deliver the verdict" in lower_q or "verdict" in lower_q:
            return ("Having considered the admissible evidence and arguments, the court will issue its verdict. "
                    "The decision will reflect the burden of proof and the credibility of the testimony presented.")

        # Witness roles: respond succinctly from the witness perspective using the most relevant context
        if "witness" in role:
            if context:
                # Prefer the first witness chunk for concise answer
                witness_chunks = [c for c in context if 'witness' in c['type']]
        if witness_chunks:
                    text = witness_chunks[0]['text']
                    return text if len(text) < 300 else text[:300] + "..."
            return "I can only speak to what I personally observed and testified to."

        # Default concise role responses (no repeated evidence listings)
        if role == "judge":
            return "Noted. Proceed in an orderly manner. Keep questions relevant and concise."
        if role == "prosecution":
            return "The State maintains that the record supports conviction beyond a reasonable doubt."
        if role == "defense":
            return "The defense maintains that reasonable doubt persists and the evidence is insufficient."
        return "Acknowledged."
    
    def get_case_summary(self) -> Dict:
        """Get a comprehensive summary of the current case"""
        if not self.current_case:
            return {"error": "No case loaded"}
        
        # Normalize evidence count and witness lists across schemas
        evidence = self.current_case.get("evidence", [])
        if isinstance(evidence, list):
            evidence_items = len(evidence)
        elif isinstance(evidence, dict):
            evidence_items = len(evidence.get("physical_evidence", []))
        else:
            evidence_items = 0

        w_group = self.current_case.get("witnesses", {})
        pro_list = w_group.get("prosecution") or w_group.get("prosecution_witnesses") or []
        def_list = w_group.get("defense") or w_group.get("defense_witnesses") or []

        # Ensure victim(s) are present under prosecution witnesses if mentioned elsewhere
        # Some schemas include victim only in evidence or parties; promote them into witness list when obvious
        try:
            # If evidence contains 'Testimony from the victim, <Name>' and victim not already in pro_list, add
            if isinstance(self.current_case.get("evidence", []), list):
                for item in self.current_case.get("evidence", []):
                    if isinstance(item, str) and "victim" in item.lower() and "testimony" in item.lower():
                        # Try to extract name after comma
                        parts = item.split(",")
                        if len(parts) >= 2:
                            victim_name = parts[1].strip()
                            names = [w.get("name") if isinstance(w, dict) else str(w) for w in pro_list]
                            if victim_name and victim_name not in names:
                                pro_list.append({"name": victim_name, "role": "Victim", "testimony": "Victim testimony referenced in evidence."})
        except Exception:
            pass
        
        return {
            "case_summary": self.current_case.get("case_summary", ""),
            "charges": self.current_case.get("charges", []),
            "evidence_items": evidence_items,
            "witnesses": {
                "prosecution": [w.get("name", "Witness") for w in pro_list],
                "defense": [w.get("name", "Witness") for w in def_list]
            },
            "session_state": self.session_state,
            "total_chunks": len(self.chunks)
        }
    
    def start_trial_phase(self, phase: str):
        """Start a specific phase of the trial"""
        valid_phases = ["pre-trial", "opening", "examination", "closing", "verdict"]
        if phase in valid_phases:
            self.session_state["phase"] = phase
            return f"Trial phase set to: {phase}"
        return f"Invalid phase. Valid phases: {valid_phases}"
    
    def simulate_courtroom_interaction(self, user_input: str, user_role: str = "defense") -> Dict:
        """Simulate a multi-participant courtroom interaction"""
        
        results = {
            "user_input": user_input,
            "user_role": user_role,
            "ai_responses": {}
        }
        
        # User acts as defense, AI responds as prosecution and judge
        if user_role == "defense":
            # AI Prosecution response
            prosecution_response = self.ask_question(
                f"Prosecution response to defense argument: {user_input}", 
                role="prosecution"
            )
            results["ai_responses"]["prosecution"] = prosecution_response
            
            # AI Judge response
            judge_response = self.ask_question(
                f"Judge ruling on this exchange between defense and prosecution: Defense said '{user_input}'. Prosecution responded '{prosecution_response['response']}'", 
                role="judge"
            )
            results["ai_responses"]["judge"] = judge_response
            
        elif user_role == "prosecution":
            # AI Defense response
            defense_response = self.ask_question(
                f"Defense response to prosecution argument: {user_input}", 
                role="defense"
            )
            results["ai_responses"]["defense"] = defense_response
            
            # AI Judge response
            judge_response = self.ask_question(
                f"Judge ruling on this exchange between prosecution and defense: Prosecution said '{user_input}'. Defense responded '{defense_response['response']}'", 
                role="judge"
            )
            results["ai_responses"]["judge"] = judge_response
        
        return results
    
    def examine_witness(self, witness_name: str, question: str, examining_role: str = "prosecution") -> Dict:
        """Simulate witness examination"""
        
        # Set active witness
        self.session_state["active_witness"] = witness_name
        
        # Determine witness type
        witness_role = "witness_prosecution"
        if self.current_case:
            w_group = self.current_case.get("witnesses", {})
            def_list = w_group.get("defense") or w_group.get("defense_witnesses") or []
            defense_witnesses = [w.get("name") for w in def_list]
            if witness_name in defense_witnesses:
                witness_role = "witness_defense"
        
        # Get witness response - be very specific about answering the exact question
        witness_query = f"As witness {witness_name}, directly answer this specific question from the {examining_role}: '{question}'. Answer only what was asked, stay in character, and base your response on your testimony from the case file."
        witness_response = self.ask_question(witness_query, role=witness_role)
        
        # Get opposing counsel reaction if desired
        opposing_role = "defense" if examining_role == "prosecution" else "prosecution"
        objection_query = (
            f"The {examining_role} just asked {witness_name}: '{question}'. "
            f"As opposing counsel, briefly react: do you object (state grounds), or if no objection, "
            f"note one key point for your future cross-examination. Keep it concise (1-2 sentences)."
        )
        objection_response = self.ask_question(objection_query, role=opposing_role)
        
        return {
            "witness_name": witness_name,
            "question": question,
            "examining_role": examining_role,
            "witness_response": witness_response,
            "opposing_counsel": objection_response
        }
