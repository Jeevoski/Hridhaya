from models.schemas import SensorWindow
from services.ml_pipeline import MLPipelineFacade
from services.ai_triage import AITriageAssistant, SymptomChatbot
from services.emergency_tools import EmergencyTools
from services.security import SecurityTools
from services.monetization import MonetizationManager

class ReactEngine:
    def __init__(self):
        self.ml_pipeline = MLPipelineFacade()
        self.triage = AITriageAssistant()
        self.chatbot = SymptomChatbot()
        self.tools = EmergencyTools()
        self.sec_tools = SecurityTools()
        self.monetization = MonetizationManager()

    async def process_sensor_window(self, data: SensorWindow) -> dict:
        """
        Background Emergency Monitor: Focuses exclusively on Accelerometer Fall & Footstep detection.
        (Runs every 3 seconds continuously)
        """
        print(f"\n[RE+ACT: MONITOR] Analyzing {len(data.accelerometer)} Vector samples for user {data.user_id}...")
        
        # 1. Sense: Perform Mathematics on the sensor vectors
        fall_data = self.ml_pipeline.dsp.detect_fall(data.accelerometer)
        fall_detected = fall_data["is_fall"]
        impact_power = fall_data["impact_power"]
        
        footsteps_count = self.ml_pipeline.dsp.extract_footsteps(data.accelerometer)
        
        # We don't read the gyroscope in the 3s emergency monitor to prevent phantom alarms while walking.
        # Fall tracking operates purely on structural impact.
        risk_score = 10.0 
        
        print(f"[RE+ACT: MONITOR] Fall={fall_detected} (Power: {impact_power:.1f} m/s^2) | Footsteps={footsteps_count}")
        
        triage_level = self.triage.triage_hierarchical(risk_score, fall_detected, footsteps_count, impact_power)
        
        # 3. Act based on Hierarchy
        action_msg = ""
        if triage_level == "FALL_RECOVERED":
            print("[RE+ACT] User fell but actively detected moving/footsteps post-impact. Classified as Nominal Case.")
            action_msg = "Logged recovered fall as nominal."
            
        elif triage_level == "CRITICAL_HIGH_FALL":
            print(f"[RE+ACT] DEVASTATING HIGH-POWER FALL ({impact_power:.1f} m/s^2) DETECTED. Bypassing safety loop for immediate Emergency Procedures!")
            await self._run_emergency_dispatch(data)
            action_msg = "High-power fall confirmed fatal. Dispatched Services instantly."
            
        elif triage_level == "POTENTIAL_FALL":
            print("[RE+ACT] Standard Collapse detected. Opening Doctor loop...")
            doc_link = self.tools.initiate_doctor_consultation(data.user_id, context="post_fall_observation")
            
            # Post-Fall Timer Verification
            escalate = await self.tools.trigger_post_fall_timer()
            if escalate:
                print("[RE+ACT] FALL FATALITY ASSUMED (No footprint/response). Dispatched Services.")
                await self._run_emergency_dispatch(data)
                action_msg = "Active Fall confirmed fatal/immobile. Dispatched Services."
            else:
                action_msg = "User responded to post-fall timer."
            
        elif triage_level == "CRITICAL_MEDICAL":
            await self._run_emergency_dispatch(data)
            action_msg = "Critical Vitals derived. Dispatched Services."
            
        elif triage_level == "MODERATE":
            escalate = await self.tools.trigger_safety_loop()
            if escalate:
                await self._run_emergency_dispatch(data)
                action_msg = "Escalated to dispatch after unresponsive Safety Loop."
            else:
                self.monetization.apply_false_emergency_fine(data.user_id)
                action_msg = "False alarm intercepted."
                
        else:
            action_msg = "Operation nominal. Signal logged."

        return {
            "action": action_msg,
            "triage_level": triage_level
        }

    async def process_digital_stethoscope(self, data: SensorWindow) -> dict:
        """
        Dedicated Intentional Gyrocardiography (GCG) Reader.
        Takes 10+ second arrays while resting on the chest to calculate precise clinical BPM and Risk.
        """
        print(f"\n[RE+ACT: STETHOSCOPE] Reading {len(data.gyroscope)} Gyro Vectors for precise Gyrocardiography...")
        
        gcg_bpm = self.ml_pipeline.dsp.extract_heart_rate_from_gyro(data.gyroscope)
        risk_score = self.ml_pipeline.ml_risk.calculate_cardiac_risk(gcg_bpm, symptoms=[])
        
        print(f"[RE+ACT: STETHOSCOPE] Derived BPM={gcg_bpm:.1f} | Risk={risk_score}%")
        
        triage_level = self.triage.triage_hierarchical(risk_score, is_fall_detected=False, footsteps=0)
        
        action_msg = "Reading complete. Vitals nominal."
        
        if triage_level == "CRITICAL_MEDICAL":
            print("[RE+ACT: STETHOSCOPE] CRITICAL ARRHYTHMIA DETECTED! Autonomous dispatch initiated.")
            await self._run_emergency_dispatch(data)
            action_msg = "Critical arrhythmias detected! Paramedics dispatched."
            
        elif triage_level == "MODERATE":
            print("[RE+ACT: STETHOSCOPE] Concerning arrhythmias. Opening Telehealth loop.")
            doc_link = self.tools.initiate_doctor_consultation(data.user_id, context="abnormal_stethoscope_reading")
            action_msg = "Concerning arrhythmias detected. Live doctor loop opened."

        return {
            "bpm": gcg_bpm,
            "risk": risk_score,
            "action": action_msg
        }

    async def process_chat_message(self, user_id: str, message: str) -> dict:
        """
        Processes Chatbot / Symptom inputs battling "Silent Attacks".
        Uses NLP to extract entities, runs them through the ML model, and acts if risk spikes.
        """
        print(f"\n[AGENT] Analysing patient chat context: '{message}'")
        
        reply, extracted_symptoms = self.chatbot.generate_response(message)
        print(f"[AGENT] Extracted Vectors: {extracted_symptoms} | Chat Reply: '{reply}'")
        
        # Synthesize a new risk score combining standard normal vitals (assuming no data) + the severe text symptoms
        new_risk_score = self.ml_pipeline.ml_risk.calculate_cardiac_risk(gcg_bpm=80.0, symptoms=extracted_symptoms)
        triage_level = self.triage.triage_hierarchical(new_risk_score, is_fall_detected=False, footsteps=5)
        
        print(f"[RE+ACT] Synthesized Risk: {new_risk_score}% | Status: {triage_level}")
        
        # Immediate dispatch bypassing physical sensors if the NLP triggers multi-symptom critical state
        if triage_level in ["CRITICAL_MEDICAL", "POTENTIAL_FALL"]:
            class StubLoc: # Mocking the edge phone location for emergency dispatch
                user_id = user_id
                location_lat = 12.9
                location_lng = 77.5
                
            print("[RE+ACT] SILENT ATTACK VERIFIED BY CHATBOT MULTI-SYMPTOM NLP.")    
            await self._run_emergency_dispatch(StubLoc)
            
        return {"agent_reply": reply, "risk_score": new_risk_score, "triage_status": triage_level}

    async def _run_emergency_dispatch(self, data):
        self.tools.dispatch_sos()
        amb_status = self.tools.check_ambulance_availability(data.location_lat, data.location_lng)
        if amb_status["available"]:
            self.tools.contact_ambulance(data.location_lat, data.location_lng, amb_status["vehicle_id"])
        
        history = self.tools.bundle_medical_data(data.user_id)
        enc = self.sec_tools.bundle_e2ee(history)
        print(f"[RE+ACT] E2EE Handover payload finalized for Dashboard.")
