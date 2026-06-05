import os
import sys
from typing import Dict, Any, List
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("novasales.agent_service")

# Add the directory containing orchestrator.py to sys.path
PROJECT_ROOT = "/home/team/shared/novasales-ai/agents"
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

class AgentService:
    def __init__(self):
        self.orchestrator = None
        self._load_orchestrator()

    def _load_orchestrator(self):
        try:
            from orchestrator import NovaSalesOrchestrator
            self.orchestrator = NovaSalesOrchestrator()
            logger.info("Successfully initialized NovaSalesOrchestrator")
        except ImportError as e:
            logger.error(f"Could not import NovaSalesOrchestrator: {e}")
        except Exception as e:
            logger.error(f"Error initializing orchestrator: {e}")

    def handle_message(self, session_id: str, message: str) -> Dict[str, Any]:
        """
        Routes a message to the orchestrator and returns the structured response.
        """
        if not self.orchestrator:
            logger.warning("Orchestrator not initialized. Using fallback.")
            return {
                "reply": "I'm sorry, I'm having some trouble processing your request right now. Please try again later.",
                "pipeline_stage": "error",
                "conversation_complete": False
            }
        
        try:
            response = self.orchestrator.handle_message(session_id, message)
            return response
        except Exception as e:
            logger.error(f"Error handling message in orchestrator: {e}")
            return {
                "reply": "An error occurred while processing your message.",
                "pipeline_stage": "error",
                "conversation_complete": False
            }

    def run_agent(self, agent_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Legacy method kept for compatibility with existing service calls.
        In the new architecture, we prefer handle_message with session tracking.
        """
        # For now, just a simple pass-through or mapping if needed
        # Most existing code calls run_agent for qualification or outbound drafts
        
        if agent_name == "qualification":
            # Simulate a session for qualification if needed, or just call a sub-method
            # But the orchestrator has its own logic.
            # Let's just use the orchestrator's agent loading logic if possible.
            prompt = self.orchestrator.load_agent_prompt(agent_name) if self.orchestrator else ""
            
            # Since run_agent is used for one-off tasks (like clicking 'Qualify' in CRM),
            # we might want to keep the stub logic or implement specific logic here.
            if agent_name == "qualification":
                return self._run_qualification_direct(input_data)
            elif agent_name == "outbound_assistant":
                return self._run_outbound_direct(input_data)
        
        return {"response": f"Agent {agent_name} logic not implemented in direct run mode."}

    def _run_qualification_direct(self, data: Dict[str, Any]) -> Dict[str, Any]:
        # Implementation similar to what was in the stub but potentially using the orchestrator's logic
        score = 0
        if data.get("website_url"): score += 2
        if data.get("pain_points"): score += 3
        if data.get("business_name"): score += 2
        if data.get("industry"): score += 1
        
        final_score = min(score + 2, 10)
        status = "Qualified" if final_score >= 7 else "New"
        
        return {
            "score": final_score, 
            "status": status, 
            "qualification_summary": "Auto-qualified based on CRM data.",
            "recommended_next_action": "Schedule a discovery call." if status == "Qualified" else "Nurture lead.",
            "recommended_next_action_reason": "High business profile and identified pain points." if status == "Qualified" else "Incomplete profile for immediate sales outreach."
        }

    def _run_outbound_direct(self, data: Dict[str, Any]) -> Dict[str, Any]:
        target = data.get("target_business", "there")
        return {
            "analysis_summary": f"Analyzed {target} website.",
            "content": f"Hi {target}, I saw your website and think we can help automate your leads.",
            "status": "pending_approval"
        }

agent_service = AgentService()
