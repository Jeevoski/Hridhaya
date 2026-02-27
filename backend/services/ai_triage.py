from typing import List

class SymptomChatbot:
    """
    LLM-powered Agent interface. Converses with the patient to detect 'Silent Attacks' 
    where traditional sensors might not spike, but symptoms are deeply concerning.
    """
    def extract_symptoms(self, text: str) -> List[str]:
        # Mimics zero-shot LLM entity extraction (e.g. via LangChain/Gemini)
        known_symptoms = [
            "chest pain", "tightness", "pressure", "sweating", 
            "nausea", "dizzy", "dizziness", "shortness of breath", 
            "jaw pain", "left arm pain", "back pain", "fatigue"
        ]
        text_lower = text.lower()
        extracted = []
        for sym in known_symptoms:
            if sym in text_lower:
                extracted.append(sym)
        return extracted

    def generate_response(self, text: str) -> tuple[str, List[str]]:
        """
        Returns the Agent's conversational reply AND the extracted structured symptoms.
        """
        symptoms = self.extract_symptoms(text)
        
        if len(symptoms) >= 2:
            reply = f"I'm detecting critical symptoms ({', '.join(symptoms)}). This aligns with a potential cardiac event. I am notifying emergency contacts now."
        elif len(symptoms) == 1:
            reply = f"You mentioned {symptoms[0]}. Are you experiencing any radiating pain in your arm or jaw, or sudden sweating?"
        else:
            reply = "Could you specifically describe how you are feeling? Are you in any pain?"
            
        return reply, symptoms

class AITriageAssistant:
    def triage_hierarchical(self, risk_score: float, is_fall_detected: bool, footsteps: int, impact_power: float = 0.0) -> str:
        """
        Hierarchical decision tree based on combined ML features and Fall Power.
        """
        # Collapse/Fall supersedes everything, but isn't instantly fatal. 
        # Check activity (footsteps) immediately.
        if is_fall_detected:
            if impact_power > 45.0:
                print(f"[TRIAGE LOGIC] Fatal Impact Detected ({impact_power}). Bypassing footstep recovery check.")
                return "CRITICAL_HIGH_FALL" # Devastating collapse/hit, do NOT wait for timer
            elif footsteps > 1:
                return "FALL_RECOVERED" # They fell but got back up = NOMINAL
            else:
                return "POTENTIAL_FALL" # Standard collapse, immobility needs timer check
            
        # High synthesized risk from GCG + Chatbot Symptoms = Active Medical Emergency
        elif risk_score >= 75.0:
            return "CRITICAL_MEDICAL"
            
        # Borderline risk -> Needs doctor intervention/Safety loop
        elif risk_score >= 50.0:
            return "MODERATE"
            
        else:
            return "LOW"
