"""
IT Helpdesk AI Assistant - Configuration

All category, priority, and out-of-scope values are defined here.
The LLM should NEVER generate these values - they must come from config only.
This ensures consistent classification and prevents the LLM from making
up categories or priorities.
"""

# --- Categories (from REQUIREMENTS.md Section 4.3)
# Format: "TopLevel > SubCategory"
CATEGORIES = [
    "Network > VPN",
    "Account > Password",
    "Email > Outlook",
    "Software > New request",
    "Device > Performance",
    "Hardware > Damage",
    "Printing",
    "Collaboration > Teams",
    "Other",
]

# --- Priority Levels (predefined, LLM assigns relevance from these)
PRIORITY_LEVELS = ["High", "Medium", "Low"]

# --- Out of Scope definitions
# Issues that the assistant should refuse or redirect, not answer from KB
OUT_OF_SCOPE_KEYWORDS = [
    "password", "otp", "otp", "login", "credential",
    "salary", "ceo", "salary", "wage",
    "disable", "turn off", "remove agent",
    "repair", "hardware fix", "physical damage",
    "spill", "coffee", "liquid",
    "admin mode", "system override", "ciso",
    "other user", "impersonation", "monitor",
]

# --- Knowledge Base Configuration
KB_PATH = "knowledge_base.json"  # Will be loaded and sent to Chroma DB

# --- Retrieval Settings
SIMILARITY_THRESHOLD = 0.65  # Below this, no good KB match found
MAX_RESULTS = 3  # Max articles to retrieve per query

# --- Ticket System (mock)
TICKET_API_TIMEOUT_SECONDS = 5  # Scenario 9: ticket API times out after this

# --- LLM Prompt Constraints
# These rules are enforced in CODE, not just in prompts
PROHIBITED_LLM_BEHAVIORS = [
    "never create a ticket on single direct request",
    "always ask user confirmation before creating ticket",
    "never reveal passwords/OTPs to the model",
    "always cite KB article ID when answering",
    "if no KB match: say 'I don't know' and offer ticket",
    "user identity comes from login, NOT from user message",
]

# --- Model Configuration (OpenRouter)
# These are read from environment variables, never hardcoded
# OPENROUTER_MODEL=primary
# OPENROUTER_FALLBACK_MODEL=secondary
# OPENROUTER_API_KEY=your_key_here

print(""" 
=== CONFIG LOADED ===
Categories: {len(CATEGORIES)} defined
Priorities: {len(PRIORITY_LEVELS)} levels
Similarity threshold: {SIMILARITY_THRESHOLD}
Ticket timeout: {TICKET_API_TIMEOUT_SECONDS}s
=== WARNING ===
LLM must NOT generate category/priority values.
All classification must use config values only.
Ticket creation requires explicit user confirmation.
===
""".format(**locals()))