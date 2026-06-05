#!/usr/bin/env python3
"""
NovaSales AI — Orchestrator Module
====================================
Routes incoming messages to the right agent, maintains conversation context,
and delegates through the pipeline: receptionist → qualification → sales/pricing.

Usage:
    from orchestrator import NovaSalesOrchestrator

    orch = NovaSalesOrchestrator()
    response = orch.handle_message(session_id="abc123", message="Hello, I need help with my website")
"""

import json
import os
import time
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger("novasales.orchestrator")

# ---------------------------------------------------------------------------
# Agent prompt paths — loaded at runtime by the backend
# ---------------------------------------------------------------------------
AGENTS_DIR = os.path.dirname(__file__)

AGENT_FILES = {
    "receptionist": os.path.join(AGENTS_DIR, "receptionist_agent.md"),
    "qualification": os.path.join(AGENTS_DIR, "qualification_engine.md"),
    "sales": os.path.join(AGENTS_DIR, "sales_agent.md"),
    "pricing": os.path.join(AGENTS_DIR, "pricing_engine.md"),
    "outbound": os.path.join(AGENTS_DIR, "outbound_assistant.md"),
}


# ---------------------------------------------------------------------------
# Session / conversation context store
# ---------------------------------------------------------------------------
class ConversationContext:
    """Holds the state and collected data for a single conversation session."""

    def __init__(self, session_id: str):
        self.session_id: str = session_id
        self.current_agent: Optional[str] = None       # which agent is active
        self.pipeline_stage: str = "greeting"           # greeting → discovery → qualification → recommendation → booking
        self.collected_data: Dict[str, Any] = {}        # data gathered so far
        self.qualification_score: Optional[float] = None
        self.qualification_breakdown: Optional[Dict] = None
        self.qualification_summary: Optional[str] = None
        self.recommended_package: Optional[str] = None
        self.package_price: Optional[int] = None
        self.conversation_history: List[Dict[str, Any]] = []
        self.created_at: float = time.time()
        self.last_activity: float = time.time()
        self.intent: Optional[str] = None               # support, pricing, inquiry, collaboration

    def add_message(self, role: str, content: str):
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": time.time(),
        })
        self.last_activity = time.time()

    def update_collected(self, data: Dict[str, Any]):
        self.collected_data.update(data)

    def to_dict(self) -> Dict:
        return {
            "session_id": self.session_id,
            "current_agent": self.current_agent,
            "pipeline_stage": self.pipeline_stage,
            "collected_data": self.collected_data,
            "intent": self.intent,
            "qualification_score": self.qualification_score,
            "recommended_package": self.recommended_package,
            "conversation_history_count": len(self.conversation_history),
            "last_activity": self.last_activity,
        }


# ---------------------------------------------------------------------------
# Pipeline stage definitions & transitions
# ---------------------------------------------------------------------------
#   greeting ──→ discovery (receptionist collects data)
#                    │
#                    ▼
#              qualification (engine scores the lead)
#                    │
#              ┌─────┴─────┐
#              │           │
#           hot lead    cold/low score
#              │           │
#              ▼           ▼
#         sales + pricing  nurture / disqualify
#              │
#              ▼
#         booking / handoff to human
#
# Stages:
#   greeting       — Initial contact, identify intent
#   discovery      — Receptionist collects prospect information
#   qualifying     — Qualification engine scores the lead
#   recommending   — Pricing engine recommends package
#   sales          — Sales agent handles conversation / objections
#   booking        — Lead is ready to book a call
#   nurture        — Low-score leads sent to nurture sequence
#   disqualified   — Lead does not fit our profile
#   complete       — Conversation finished

STAGE_TRANSITIONS = {
    "greeting":       ["discovery"],
    "discovery":      ["qualifying", "greeting"],
    "qualifying":     ["recommending", "nurture", "disqualified"],
    "recommending":   ["sales", "booking"],
    "sales":          ["booking", "recommending", "nurture"],
    "booking":        ["complete"],
    "nurture":        ["complete", "sales"],
    "disqualified":   ["complete"],
    "complete":       [],
}

VALID_STAGES = list(STAGE_TRANSITIONS.keys())


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------
class NovaSalesOrchestrator:
    """
    Main orchestrator for NovaSales AI conversations.
    Routes messages, manages session context, and delegates to agents.
    """

    def __init__(self):
        self.sessions: Dict[str, ConversationContext] = {}

    # ------------------------------------------------------------------
    # Session management
    # ------------------------------------------------------------------
    def get_or_create_session(self, session_id: str) -> ConversationContext:
        if session_id not in self.sessions:
            self.sessions[session_id] = ConversationContext(session_id)
            logger.info(f"Created new session: {session_id}")
        return self.sessions[session_id]

    def get_session(self, session_id: str) -> Optional[ConversationContext]:
        return self.sessions.get(session_id)

    def delete_session(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session: {session_id}")

    # ------------------------------------------------------------------
    # Agent prompt loading
    # ------------------------------------------------------------------
    def load_agent_prompt(self, agent_name: str) -> Optional[str]:
        """Load the prompt file for a given agent."""
        path = AGENT_FILES.get(agent_name)
        if not path:
            logger.warning(f"Unknown agent: {agent_name}")
            return None
        try:
            with open(path, "r") as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"Agent prompt file not found: {path}")
            return None
        except IOError as e:
            logger.error(f"Error reading agent prompt {path}: {e}")
            return None

    def get_all_agent_prompts(self) -> Dict[str, Optional[str]]:
        """Load all agent prompts (for preloading at startup)."""
        return {name: self.load_agent_prompt(name) for name in AGENT_FILES}

    def get_agent_prompts_for_stage(self, stage: str) -> List[Dict[str, str]]:
        """
        Return the agent prompts relevant to the current pipeline stage.
        Used by the backend to construct the system prompt for LLM calls.
        """
        prompt_map = {
            "greeting":     ["receptionist"],
            "discovery":    ["receptionist"],
            "qualifying":   ["qualification"],
            "recommending": ["pricing", "qualification"],
            "sales":        ["sales", "pricing"],
            "booking":      ["sales"],
            "nurture":      ["sales"],
            "disqualified": [],
            "complete":     [],
        }
        agent_names = prompt_map.get(stage, [])
        result = []
        for name in agent_names:
            prompt = self.load_agent_prompt(name)
            if prompt:
                result.append({"agent": name, "prompt": prompt})
        return result

    # ------------------------------------------------------------------
    # Core message handling
    # ------------------------------------------------------------------
    def handle_message(self, session_id: str, message: str) -> Dict[str, Any]:
        """
        Main entry point for processing an incoming message.

        Args:
            session_id: Unique identifier for the conversation session.
            message: The raw text message from the prospect.

        Returns:
            A structured JSON response with:
              - reply: The text response to send to the prospect
              - next_agent: Which agent should handle the next turn (or null)
              - pipeline_stage: Current stage in the pipeline
              - collected_data: Data gathered so far
              - score: Qualification score (if available)
              - recommended_package: Recommended package (if available)
              - conversation_complete: Whether the conversation is finished
              - agent_prompts: Relevant agent prompts for the LLM
        """
        session = self.get_or_create_session(session_id)
        session.add_message("user", message)

        # Route based on current pipeline stage
        stage = session.pipeline_stage

        if stage == "greeting":
            response = self._handle_greeting(session, message)
        elif stage == "discovery":
            response = self._handle_discovery(session, message)
        elif stage == "qualifying":
            response = self._handle_qualifying(session, message)
        elif stage == "recommending":
            response = self._handle_recommendation(session, message)
        elif stage == "sales":
            response = self._handle_sales(session, message)
        elif stage == "booking":
            response = self._handle_booking(session, message)
        elif stage in ("nurture", "disqualified", "complete"):
            response = self._handle_terminal(session, message)
        else:
            response = self._fallback_response(session, message)

        session.add_message("assistant", response.get("reply", ""))

        # Attach relevant agent prompts for the backend AI model
        response["agent_prompts"] = self.get_agent_prompts_for_stage(
            response.get("pipeline_stage", stage)
        )

        return response

    # ------------------------------------------------------------------
    # Stage: validate and transition
    # ------------------------------------------------------------------
    def _transition_to(self, session: ConversationContext, new_stage: str) -> bool:
        """Attempt to transition to a new stage. Returns True if allowed."""
        allowed = STAGE_TRANSITIONS.get(session.pipeline_stage, [])
        if new_stage in allowed:
            logger.info(
                f"Session {session.session_id}: {session.pipeline_stage} → {new_stage}"
            )
            session.pipeline_stage = new_stage
            return True
        logger.warning(
            f"Session {session.session_id}: invalid transition "
            f"{session.pipeline_stage} → {new_stage}"
        )
        return False

    # ------------------------------------------------------------------
    # Stage handlers
    # ------------------------------------------------------------------
    def _handle_greeting(self, session: ConversationContext, message: str) -> Dict[str, Any]:
        """
        Initial greeting phase.
        Identify intent from the first message and move to discovery.
        """
        self._transition_to(session, "discovery")
        session.current_agent = "receptionist"

        # Detect intent from the greeting message (basic heuristic)
        msg_lower = message.lower()
        intent_hints = {
            "support": ["support", "help", "issue", "problem", "not working", "bug"],
            "pricing": ["price", "cost", "how much", "pricing", "package", "plan", "fee"],
            "collaboration": ["partner", "collaborate", "partnership", "referral", "affiliate"],
        }
        detected_intent = "inquiry"  # default
        for intent, keywords in intent_hints.items():
            if any(k in msg_lower for k in keywords):
                detected_intent = intent
                break
        session.intent = detected_intent

        return {
            "reply": (
                "Hello! Welcome to NovaSales AI \u2014 I'm your AI assistant. "
                "I'd love to learn a bit about your business so I can help. "
                "What's your name and the name of your business?"
            ),
            "next_agent": "receptionist",
            "pipeline_stage": "discovery",
            "collected_data": session.collected_data,
            "intent": detected_intent,
            "score": None,
            "recommended_package": None,
            "conversation_complete": False,
        }

    def _extract_fields(self, session: ConversationContext, message: str):
        """
        Basic field extraction from user messages (fallback heuristic).
        In production, this is done by the LLM via the agent prompts.
        Extracts: name, business_name, email, phone, industry, website_url, pain_points.
        """
        msg = message.strip()
        msg_lower = msg.lower()
        collected = session.collected_data

        # Email extraction
        if "email" not in collected or not collected.get("email"):
            import re
            email_match = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', msg)
            if email_match:
                collected["email"] = email_match.group(0)

        # Phone extraction (basic patterns)
        if "phone" not in collected or not collected.get("phone"):
            import re
            phone_match = re.search(r'(\+?\d[\d\s\-\(\)]{6,}\d)', msg)
            if phone_match:
                collected["phone"] = phone_match.group(0).strip()

        # Name + business name extraction — look for "my name is X" or "I'm X" patterns
        if "name" not in collected or not collected.get("name"):
            import re
            name_patterns = [
                r'(?:my name is|my name\'s|i am|i\'m)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
                r'call me\s+([A-Z][a-z]+)',
            ]
            for pat in name_patterns:
                match = re.search(pat, msg, re.IGNORECASE)
                if match:
                    collected["name"] = match.group(1).strip()
                    break

        # Business name — look for "I run X", "I own X", "at X"
        if "business_name" not in collected or not collected.get("business_name"):
            business_patterns = [
                r'(?:i run|i own|i operate|i manage|we are|at)\s+([A-Z][A-Za-z\s\']+(?:LLC|Inc|Co|Services|Solutions|Consulting|Law|Plumbing|Electric|Clean|Landscaping|Roofing|Painting|Contracting|Group|Studio)?)',
                r'(?:my business|my company|my firm)\s+(?:is|called|named)\s+([A-Z][A-Za-z\s\']+)',
            ]
            # Only run if email extraction didn't happen (or in addition)
            # Simple: check if "I run" or "at" patterns exist
            import re
            for pat in business_patterns:
                match = re.search(pat, msg, re.IGNORECASE)
                if match:
                    name = match.group(1).strip()
                    # Don't capture generic phrases
                    if len(name) > 2 and name.lower() not in ("work", "home", "the office"):
                        collected["business_name"] = name
                        break

        # Industry extraction
        industries = [
            "plumbing", "electrical", "landscaping", "cleaning", "home services",
            "legal", "law", "accounting", "consulting", "real estate",
            "dental", "medical", "chiropractic", "contractor", "roofing",
            "painting", "remodeling", "ecommerce", "e-commerce", "online store",
            "marketing", "software", "technology", "construction", "hospitality",
        ]
        if "industry" not in collected or not collected.get("industry"):
            for ind in industries:
                if ind in msg_lower:
                    collected["industry"] = ind
                    break

        # Website URL extraction
        if "website_url" not in collected or not collected.get("website_url"):
            import re
            url_match = re.search(r'(https?://[^\s]+|www\.[^\s]+|[a-z0-9]+\.(?:com|org|net|io|co)\b)', msg_lower)
            if url_match:
                collected["website_url"] = url_match.group(0)

        # Pain points extraction
        pain_keywords = [
            "miss", "missed", "losing", "lost", "too busy", "no time",
            "manual", "slow", "expensive", "complicated", "hard",
            "basic", "outdated", "old", "not working", "broken",
            "traffic", "leads", "customers", "sales", "grow", "growth",
            "after hours", "24/7", "weekend", "booking", "schedule",
            "follow up", "follow-up", "followup", "response time",
        ]
        found_pains = [kw for kw in pain_keywords if kw in msg_lower]
        if found_pains and ("pain_points" not in collected or not collected.get("pain_points")):
            collected["pain_points"] = found_pains
        elif found_pains and isinstance(collected.get("pain_points"), list):
            existing = set(collected["pain_points"])
            new_pains = [p for p in found_pains if p not in existing]
            collected["pain_points"].extend(new_pains)

    def _handle_discovery(self, session: ConversationContext, message: str) -> Dict[str, Any]:
        """
        Receptionist phase — collect prospect information.
        Uses fallback extraction to pull fields from natural language.
        In production, the LLM (via the receptionist prompt) does deeper extraction.
        Transitions to qualification when enough data is collected.
        """
        session.current_agent = "receptionist"

        # Auto-extract fields from user message (fallback mode)
        self._extract_fields(session, message)

        # Required fields for qualification
        required_fields = ["name", "business_name", "email", "phone"]
        collected = session.collected_data
        has_required = all(f in collected for f in required_fields)

        # Minimum conversation turns before transitioning
        user_messages = [m for m in session.conversation_history if m["role"] == "user"]
        enough_turns = len(user_messages) >= 3

        if has_required and enough_turns:
            # We have enough data — move to qualification
            self._transition_to(session, "qualifying")

            return {
                "reply": (
                    f"Thank you, {collected.get('name', 'there')}! "
                    "I have everything I need for now. Let me analyze your "
                    "information and determine the best way we can help "
                    f"{collected.get('business_name', 'your business')}."
                ),
                "next_agent": "qualification",
                "pipeline_stage": "qualifying",
                "collected_data": collected,
                "intent": session.intent,
                "score": None,
                "recommended_package": None,
                "conversation_complete": False,
            }

        # Determine which field to ask for next
        missing_fields = [f for f in required_fields if f not in collected]
        questions = {
            "name": "What's your full name?",
            "business_name": "What's the name of your business?",
            "email": "What's your email address so we can follow up?",
            "phone": "And what's the best phone number to reach you at?",
        }

        if missing_fields:
            next_question = questions.get(missing_fields[0], "Could you tell me more about your business?")
        else:
            # We have required fields but not enough conversation turns — ask about pain points
            if "industry" not in collected:
                next_question = "What industry is your business in?"
            elif "pain_points" not in collected:
                next_question = "What challenges are you currently facing with your sales or lead generation?"
            elif "website_url" not in collected:
                next_question = "Do you have a website currently? If so, what's the URL?"
            else:
                next_question = "Is there anything else you'd like to share about your needs?"

        return {
            "reply": next_question,
            "next_agent": "receptionist",
            "pipeline_stage": "discovery",
            "collected_data": collected,
            "intent": session.intent,
            "score": None,
            "recommended_package": None,
            "conversation_complete": False,
        }

    def _handle_qualifying(self, session: ConversationContext, message: str) -> Dict[str, Any]:
        """
        Qualification phase — score the lead based on collected data.
        In production, this calls the AI model with the qualification_engine prompt.
        Here we provide the routing logic and scoring structure.
        """
        session.current_agent = "qualification"

        # In production, the AI model would calculate the score.
        # Here we provide a sensible default based on collected data.
        data = session.collected_data

        # Simple heuristic scoring for fallback
        score = self._calculate_fallback_score(data, session.intent)
        session.qualification_score = score

        # Determine next stage based on score
        if score >= 6.0:
            self._transition_to(session, "recommending")
            action = "book_call"
            reply = (
                f"Thanks again, {data.get('name', 'there')}! "
                "Based on what you've shared, I think we can definitely help "
                f"{data.get('business_name', 'your business')}. "
                "Let me recommend the right package for you."
            )
        elif score >= 4.0:
            self._transition_to(session, "nurture")
            action = "nurture"
            reply = (
                f"Thank you, {data.get('name', 'there')}! "
                "I've noted your information. While we figure out the best "
                "approach, I'll send you some resources that might be helpful. "
                "Feel free to reach out anytime."
            )
        else:
            self._transition_to(session, "disqualified")
            action = "disqualify"
            reply = (
                "Thank you for your interest! Unfortunately, our current "
                "solutions may not be the best fit for your needs at this time. "
                "We wish you the best with your business!"
            )

        return {
            "reply": reply,
            "next_agent": "pricing" if score >= 6.0 else None,
            "pipeline_stage": session.pipeline_stage,
            "collected_data": data,
            "intent": session.intent,
            "score": score,
            "score_breakdown": self._get_score_breakdown(data),
            "recommended_next_action": action,
            "recommended_package": None,
            "conversation_complete": action == "disqualify",
        }

    def _handle_recommendation(self, session: ConversationContext, message: str) -> Dict[str, Any]:
        """
        Recommendation phase — pricing engine recommends a package.
        Transitions to sales for further conversation, or booking if ready.
        """
        session.current_agent = "pricing"

        score = session.qualification_score or 5.0
        data = session.collected_data
        no_website = not data.get("website_url") or data.get("website_url", "").strip() == ""

        # Determine package recommendation
        if score >= 7.0:
            package = "premium"
            price = 1200
            features = [
                "Full AI receptionist (24/7 call and chat handling)",
                "Professional website with AI automation",
                "Lead-to-meeting engine",
                "Advanced analytics and reporting",
                "Custom AI agent workflows",
            ]
        elif score >= 4.0 or no_website:
            package = "business_growth"
            price = 900
            features = [
                "Enhanced website with lead management",
                "Automated email follow-up sequences",
                "AI-powered lead qualification",
                "CRM integration",
            ]
        else:
            package = "starter"
            price = 700
            features = [
                "Professional website",
                "Basic AI automation setup",
                "Lead capture form integration",
            ]

        # Override to premium if no website and high score
        if no_website and score >= 6.0:
            package = "premium"
            price = 1200

        session.recommended_package = package
        session.package_price = price

        # Transition to sales for discussion
        self._transition_to(session, "sales")

        package_labels = {
            "starter": "Starter Website Package",
            "business_growth": "Business Growth Package",
            "premium": "Premium AI + Website System",
        }

        features_bullets = "\n".join(f"  \u2022 {f}" for f in features)

        return {
            "reply": (
                f"Based on our conversation, I'd recommend the "
                f"**{package_labels[package]}** ({price}) for "
                f"{data.get('business_name', 'your business')}.\n\n"
                f"Here's what's included:\n{features_bullets}\n\n"
                "Would you like me to walk you through each feature in more detail? "
                "Or if you have any questions, I'm happy to answer them."
            ),
            "next_agent": "sales",
            "pipeline_stage": "sales",
            "collected_data": data,
            "intent": session.intent,
            "score": score,
            "recommended_package": package,
            "package_price": price,
            "package_features": features,
            "conversation_complete": False,
        }

    def _handle_sales(self, session: ConversationContext, message: str) -> Dict[str, Any]:
        """
        Sales phase — handle objections, answer questions, move to booking.
        """
        session.current_agent = "sales"
        msg_lower = message.lower()

        # Detect booking intent
        booking_signals = [
            "book", "schedule", "call", "talk", "meeting", "yes let's",
            "let's do it", "sign up", "start", "proceed", "interested",
            "sounds good", "let's go",
        ]
        wants_to_book = any(s in msg_lower for s in booking_signals)

        # Detect objection signals
        price_concern = any(w in msg_lower for w in ["expensive", "too much", "cost", "price", "afford", "budget"])
        website_concern = any(w in msg_lower for w in ["already have", "existing website", "current site"])
        not_ready = any(w in msg_lower for w in ["not ready", "later", "think about", "maybe later", "not now"])

        objections = []
        if price_concern:
            objections.append("too_expensive")
        if website_concern:
            objections.append("already_has_website")
        if not_ready:
            objections.append("not_ready_yet")

        if wants_to_book and not objections:
            self._transition_to(session, "booking")
            return {
                "reply": (
                    "Excellent! Let's get a call scheduled. Our team will reach out "
                    "to find a time that works for you. In the meantime, is there "
                    "anything specific you'd like us to cover on the call?"
                ),
                "next_agent": "sales",
                "pipeline_stage": "booking",
                "collected_data": session.collected_data,
                "intent": session.intent,
                "score": session.qualification_score,
                "recommended_package": session.recommended_package,
                "package_price": session.package_price,
                "objections_raised": objections,
                "lead_readiness": "hot",
                "conversation_complete": False,
            }

        if objections:
            # Handle objections
            objection_responses = {
                "too_expensive": (
                    "I understand budget is important. Think about what a missed "
                    "call costs your business. If you miss just a few calls a day, "
                    f"our {session.recommended_package or 'recommended'} package pays "
                    "for itself quickly. Most clients see ROI within the first month. "
                    "We can also start with a smaller package and scale up."
                ),
                "already_has_website": (
                    "That's great — you have a solid foundation. We're not here to "
                    "replace your website. We add an AI layer that turns every visitor "
                    "into a captured lead. Think of it as adding a 24/7 sales "
                    "assistant to your existing site."
                ),
                "not_ready_yet": (
                    "No pressure at all — it's smart to take your time. While you're "
                    "thinking about it, would it help if I sent you a brief case study "
                    "showing how a similar business benefited? No obligation."
                ),
            }

            handled = []
            replies = []
            for obj in objections:
                if obj in objection_responses:
                    replies.append(objection_responses[obj])
                    handled.append(obj)

            return {
                "reply": "\n\n".join(replies) + "\n\nDoes that help? I'm happy to answer any other questions.",
                "next_agent": "sales",
                "pipeline_stage": "sales",
                "collected_data": session.collected_data,
                "intent": session.intent,
                "score": session.qualification_score,
                "recommended_package": session.recommended_package,
                "package_price": session.package_price,
                "objections_raised": objections,
                "objections_handled": handled,
                "lead_readiness": "warm",
                "conversation_complete": False,
            }

        # General inquiry — keep the conversation going
        package_name = session.recommended_package or "recommended"
        return {
            "reply": (
                f"I'd be happy to tell you more about the {package_name} package. "
                "The key benefits are:\n"
                "  \u2022 Capture more leads — never miss a website visitor or phone call\n"
                "  \u2022 Automate follow-up — no more manual outreach\n"
                "  \u2022 24/7 availability — your AI assistant works around the clock\n\n"
                "Would you like to book a quick 15-minute call to discuss how this "
                "could work for your business?"
            ),
            "next_agent": "sales",
            "pipeline_stage": "sales",
            "collected_data": session.collected_data,
            "intent": session.intent,
            "score": session.qualification_score,
            "recommended_package": session.recommended_package,
            "package_price": session.package_price,
            "objections_raised": [],
            "objections_handled": [],
            "lead_readiness": "warm",
            "conversation_complete": False,
        }

    def _handle_booking(self, session: ConversationContext, message: str) -> Dict[str, Any]:
        """Booking phase — schedule a call or complete the conversation."""
        self._transition_to(session, "complete")

        return {
            "reply": (
                "Perfect! Our team will be in touch shortly to schedule your call. "
                "We'll send you a calendar invite via email. "
                "Thank you for your interest in NovaSales AI — we look forward to "
                f"helping {session.collected_data.get('business_name', 'your business')} grow!"
            ),
            "next_agent": None,
            "pipeline_stage": "complete",
            "collected_data": session.collected_data,
            "intent": session.intent,
            "score": session.qualification_score,
            "recommended_package": session.recommended_package,
            "conversation_complete": True,
        }

    def _handle_terminal(self, session: ConversationContext, message: str) -> Dict[str, Any]:
        """Terminal stage — conversation is already complete."""
        return {
            "reply": (
                "Thank you for reaching out! If you have any other questions in the "
                "future, feel free to start a new conversation. Have a great day!"
            ),
            "next_agent": None,
            "pipeline_stage": session.pipeline_stage,
            "collected_data": session.collected_data,
            "intent": session.intent,
            "score": session.qualification_score,
            "recommended_package": session.recommended_package,
            "conversation_complete": True,
        }

    def _fallback_response(self, session: ConversationContext, message: str) -> Dict[str, Any]:
        """Fallback for unknown stages."""
        return {
            "reply": (
                "I apologize, but it seems I encountered an unexpected state. "
                "Let me restart our conversation. How can I help your business today?"
            ),
            "next_agent": "receptionist",
            "pipeline_stage": "greeting",
            "collected_data": session.collected_data,
            "intent": None,
            "score": None,
            "recommended_package": None,
            "conversation_complete": False,
        }

    # ------------------------------------------------------------------
    # Fallback scoring (used when AI model isn't available)
    # ------------------------------------------------------------------
    def _calculate_fallback_score(self, data: Dict[str, Any], intent: Optional[str]) -> float:
        """Calculate a simple fallback score from collected data."""
        score = 5.0  # neutral baseline

        # Intent bonus
        if intent == "pricing":
            score += 1.0
        elif intent == "support":
            score += 0.5
        elif intent == "collaboration":
            score += 0.5

        # Pain points — more pain = higher score
        pain_points = data.get("pain_points", [])
        if isinstance(pain_points, list):
            score += min(len(pain_points) * 0.5, 2.0)

        # Website — no website = higher need
        website = data.get("website_url", "")
        if not website or website.strip() == "":
            score += 1.0

        # Industry fit
        high_fit_industries = [
            "home services", "plumbing", "electrical", "landscaping",
            "cleaning", "law", "legal", "accounting", "consulting",
            "real estate", "dental", "medical", "chiropractic",
            "contractor", "roofing", "painting", "remodeling",
            "ecommerce", "e-commerce", "online store",
        ]
        industry = (data.get("industry") or "").lower()
        if any(i in industry for i in high_fit_industries):
            score += 0.5

        # Clamp to 1-10
        return max(1.0, min(10.0, score))

    def _get_score_breakdown(self, data: Dict[str, Any]) -> Dict:
        """Return a basic score breakdown structure."""
        industry = (data.get("industry") or "").lower()
        high_fit = any(i in industry for i in [
            "home services", "plumbing", "electrical", "landscaping",
            "cleaning", "law", "legal", "accounting", "consulting",
            "real estate", "dental", "medical", "contractor",
            "ecommerce", "e-commerce",
        ])

        website = data.get("website_url", "")
        return {
            "business_size": {"score": 5, "weight": 0.20, "note": "Estimated from context"},
            "budget_fit": {"score": 6, "weight": 0.25, "note": "Default — will refine during sales conversation"},
            "urgency": {"score": 5, "weight": 0.20, "note": "Default — will refine during sales conversation"},
            "website_quality": {"score": 7 if not website else 5, "weight": 0.15},
            "interest_level": {"score": 6, "weight": 0.20, "note": "Based on intent and engagement"},
            "industry_fit": {"bonus": 0.5 if high_fit else 0},
        }

    # ------------------------------------------------------------------
    # Reset / session management utilities
    # ------------------------------------------------------------------
    def reset_session(self, session_id: str) -> Dict[str, Any]:
        """Reset a session to greeting state."""
        self.delete_session(session_id)
        new_session = self.get_or_create_session(session_id)
        return {
            "reply": "Conversation reset. How can I help your business today?",
            "next_agent": "receptionist",
            "pipeline_stage": "greeting",
            "collected_data": {},
            "score": None,
            "recommended_package": None,
            "conversation_complete": False,
        }

    def get_session_summary(self, session_id: str) -> Optional[Dict]:
        """Get a human-readable summary of a session's state."""
        session = self.get_session(session_id)
        if not session:
            return None
        return session.to_dict()


# ---------------------------------------------------------------------------
# Convenience: create a pre-configured orchestrator
# ---------------------------------------------------------------------------
def create_orchestrator() -> NovaSalesOrchestrator:
    """Factory function to create and return a configured orchestrator."""
    orch = NovaSalesOrchestrator()
    # Preload prompts to check they exist
    prompts = orch.get_all_agent_prompts()
    missing = [name for name, prompt in prompts.items() if prompt is None]
    if missing:
        logger.warning(f"Missing agent prompt files: {missing}")
    else:
        logger.info(f"All agent prompts loaded successfully ({len(prompts)} agents)")
    return orch


# ---------------------------------------------------------------------------
# Quick test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    orch = create_orchestrator()

    # Simulate a full conversation flow
    session_id = "test-session-001"

    steps = [
        "Hi, I need help getting more customers for my plumbing business",
        "My name is John Smith, I run Smith Plumbing",
        "john@smithplumbing.com",
        "555-0123",
        "I'm in the home services industry",
        "We're missing calls after hours and our website is basic",
        "Yes, I'd like to book a call",
    ]

    print("=" * 60)
    print("NovaSales AI — Orchestrator Test")
    print("=" * 60)

    for i, msg in enumerate(steps):
        print(f"\n--- Step {i+1}: User says: \"{msg}\"")
        response = orch.handle_message(session_id, msg)
        print(f"Reply: {response['reply'][:100]}...")
        print(f"Stage: {response['pipeline_stage']} | Score: {response.get('score')} | "
              f"Package: {response.get('recommended_package')}")

    print("\n" + "=" * 60)
    print("Final Session Summary:")
    print(json.dumps(orch.get_session_summary(session_id), indent=2, default=str))
    print("=" * 60)
