"""
IT Helpdesk AI Assistant - Single Page UI

Features:
- Single login page (uid/password) for both admin and users
- User view: chat history on left, live tickets on top bar
- Admin view: cards for all users, dashboard with ticket filtering/ranking
- Ticket status changes reflected in real-time

Tech: Streamlit for rapid UI development
"""

import sys
import os
# Add src directory to path so api.main can be imported regardless of working directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import streamlit as st
import sqlite3
import hashlib
import os
import json
from datetime import datetime

# Import our assistant modules
from api.main import init_db, get_user, verify_password, chat, get_user_tickets, get_all_tickets, add_conversation, get_conversation_history

# Page config
st.set_page_config(
    page_title="IT Helpdesk AI Assistant",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------

def init_session_state():
    """Initialize Streamlit session state variables."""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "user_uid" not in st.session_state:
        st.session_state.user_uid = None
    if "user_name" not in st.session_state:
        st.session_state.user_name = None
    if "page" not in st.session_state:
        st.session_state.page = "login"  # "login" or "dashboard"
    if "messages" not in st.session_state:
        st.session_state.messages = []  # Chat messages
    if "ticket_filters" not in st.session_state:
        st.session_state.ticket_filters = {"status": "all", "priority": "all"}


# ---------------------------------------------------------------------------
# Authentication Functions
# ---------------------------------------------------------------------------

def authenticate(uid: str, password: str) -> bool:
    """Authenticate user against SQLite database."""
    if verify_password(uid, password):
        st.session_state.logged_in = True
        st.session_state.user_uid = uid
        st.session_state.user_name = get_user(uid)["name"]
        st.session_state.page = "dashboard"
        # Load conversation history
        st.session_state.messages = get_conversation_history(uid)
        return True
    else:
        st.error("Invalid uid or password. Please try again.")
        return False


# ---------------------------------------------------------------------------
# Login Page
# ---------------------------------------------------------------------------

def login_page():
    """Display the login page."""
    st.title("🏢 IT Helpdesk AI Assistant")
    st.subheader("Login")
    
    with st.form("login_form"):
        uid = st.text_input("User ID (uid)", placeholder="e.g., amit.s, neha.r")
        password = st.text_input("Password", type="password", placeholder="Your password")
        login_button = st.form_submit_button("Login")
    
    if login_button:
        if uid and password:
            authenticate(uid, password)
        else:
            st.error("Please enter both uid and password.")


# ---------------------------------------------------------------------------
# Dashboard - User View
# ---------------------------------------------------------------------------

def user_dashboard():
    """Display the user dashboard with chat and tickets."""
    uid = st.session_state.user_uid
    user_name = st.session_state.user_name
    
    st.sidebar.title(f"Welcome, {user_name} 👋")
    
    # Logout button
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_uid = None
        st.session_state.user_name = None
        st.session_state.page = "login"
        st.rerun()
    
    # --- Left Panel: Chat History ---
    st.sidebar.markdown("### 📜 Chat History")
    
    if st.session_state.messages:
        for msg in st.session_state.messages:
            role = msg["role"]
            content = msg["content"]
            
            # Display different avatar/styles based on role
            with st.sidebar.container():
                if role == "user":
                    st.markdown(f"**You:** {content}")
                else:
                    st.markdown(f"**Assistant:** {content}")
    else:
        st.sidebar.info("No chat history yet. Start by sending a message!")
    
    # --- Top Bar: Live Ticket Statuses ---
    st.sidebar.markdown("### 🎫 My Live Tickets")
    
    user_tickets = get_user_tickets(uid)
    
    if user_tickets:
        for ticket in user_tickets:
            ticket_id = ticket["ticket_id"]
            category = ticket["category"]
            priority = ticket["priority"]
            summary = ticket["summary"]
            status = ticket["status"]
            
            # Color code priority
            priority_color = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(priority, "⚪")
            
            # Status badge
            if status == "open":
                status_label = f"🟡 {status.upper()}"
            elif status in ["resolved", "closed"]:
                status_label = f"✅ {status.upper()}"
            else:
                status_label = f"• {status.upper()}"
            
            with st.sidebar.expander(f"{ticket_id} - {priority_color} {priority}"):
                st.markdown(f"**Summary:** {summary}")
                st.markdown(f"**Status:** {status_label}")
                st.markdown(f"**Category:** {category}")
                st.caption(f"Created: {ticket['created_at']}")
    else:
        st.sidebar.info("You have no open tickets.")
    
    # --- Main Area: Chat Interface ---
    st.title("🎫 IT Helpdesk AI Assistant")
    st.caption(f"Logged in as: {user_name} ({uid})")
    
    # Chat display area
    chat_container = st.container()
    
    with chat_container:
        for msg in st.session_state.messages:
            role = msg["role"]
            content = msg["content"]
            
            if role == "user":
                st.markdown(f"**You:** {content}")
            else:
                # Check if response contains ticket info
                if "Ticket created:" in content:
                    # Extract ticket ID
                    import re
                    ticket_match = re.search(r"Ticket created: (INC-\d+)", content)
                    if ticket_match:
                        st.markdown(f"**Assistant:** {content}")
                    else:
                        st.markdown(f"**Assistant:** {content}")
                else:
                    st.markdown(f"**Assistant:** {content}")
    
    # --- Message Input ---
    st.markdown("---")
    
    # Check if user has an active ticket flow pending
    col1, col2 = st.columns([4, 1])
    
    with col1:
        user_input = st.text_input(
            "Type your IT issue here...",
            placeholder="e.g., My VPN keeps disconnecting",
            key="user_input",
        )
    
    with col2:
        send_button = st.button("Send", use_container_width=True)
    
    # --- Process Send ---
    result = None  # Initialize result
    
    if send_button and user_input:
        # Process the message through the assistant
        with st.spinner("Assistant is thinking..."):
            result = chat(uid, user_input)
        
        # Add user message to display
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Display the assistant response
        if result.get("response"):
            st.session_state.messages.append({"role": "assistant", "content": result["response"]})
        
        # Refresh to show new messages
        st.rerun()
    
    # --- Ticket Creation Flow ---
    # If ticket was just created, show confirmation (only if result was set)
    if result is not None and result.get("ticket_created") and "ticket_id" in str(result):
        st.success(f"✅ Ticket created: {result['ticket_id']}. A helpdesk agent will assist you shortly.")
        # Add a small delay then rerun to clear the flow
        if st.button("OK"):
            st.rerun()


# ---------------------------------------------------------------------------
# Dashboard - Admin View
# ---------------------------------------------------------------------------

def admin_dashboard():
    """Display the admin dashboard with all users and tickets."""
    uid = st.session_state.user_uid
    user_name = st.session_state.user_name
    
    st.sidebar.title(f"Admin: {user_name} 👨‍💼")
    
    # Logout button
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_uid = None
        st.session_state.user_name = None
        st.session_state.page = "login"
        st.rerun()
    
    # --- Filter Tickets ---
    st.sidebar.markdown("### 📊 Ticket Filters")
    
    # Get all tickets
    all_tickets = get_all_tickets()
    
    # Filter by status
    status_options = ["All", "Open", "Resolved", "Closed"]
    selected_status = st.sidebar.radio("Status filter", status_options, index=0)
    
    # Filter by priority
    priority_options = ["All", "High", "Medium", "Low"]
    selected_priority = st.sidebar.radio("Priority filter", priority_options, index=0)
    
    # Apply filters
    filtered_tickets = all_tickets
    if selected_status != "All":
        filtered_tickets = [t for t in filtered_tickets if t["status"] == selected_status]
    if selected_priority != "All":
        filtered_tickets = [t for t in filtered_tickets if t["priority"] == selected_priority]
    
    # --- Users Cards Section ---
    st.sidebar.markdown("### 👥 User Cards")
    
    # Get unique user UIDs from tickets
    user_uids = list(set(t["user_uid"] for t in filtered_tickets))
    
    # Also add users who have had conversations
    # For now, show all known users from REQUIREMENTS.md
    known_users = ["amit.s", "neha.r", "rahul.m", "sana.k", "vikram.p", "divya.n", "arjun.t"]
    
    # Create cards for each user
    cols = st.sidebar.columns(2)
    for i, uid in enumerate(known_users):
        with cols[i % 2]:
            # Check if user has tickets or conversations
            user_tickets_count = sum(1 for t in all_tickets if t["user_uid"] == uid)
            user_recent_tickets = [t for t in all_tickets if t["user_uid"] == uid][:3]  # Last 3
            
            # Count open tickets
            open_tickets = sum(1 for t in all_tickets if t["user_uid"] == uid and t["status"] == "Open")
            
            # Determine badge
            if open_tickets > 0:
                badge = f"🟡 {open_tickets}"
            else:
                badge = "⚪ 0"
            
            # Check if user is the logged-in admin (shouldn't happen, but safety)
            is_current_user = (uid == uid)  # This will always be True, just a placeholder
            
            st.markdown(f"**{uid}**")
            st.caption(f"{badge}")
            if st.button(f"View Chats", key=f"view_{uid}", use_container_width=True):
                st.session_state.admin_view_user = uid
                st.rerun()
            st.markdown("")  # spacer
    
    # --- Main Area: Tickets Dashboard ---
    st.title("📡 IT Helpdesk Dashboard")
    st.caption(f"Admin View | {len(filtered_tickets)} tickets shown (filtered from {len(all_tickets)} total)")
    
    # Tickets table
    if filtered_tickets:
        st.markdown("### All Tickets")
        
        # Create a nice table
        for ticket in filtered_tickets:
            uid = ticket["user_uid"]
            ticket_id = ticket["ticket_id"]
            category = ticket["category"]
            priority = ticket["priority"]
            summary = ticket["summary"]
            status = ticket["status"]
            created = ticket["created_at"]
            
            # Priority color
            priority_color = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(priority, "⚪")
            
            # Status badge
            if status == "open":
                status_badge = f"🟡 Open"
            elif status in ["resolved", "closed"]:
                status_badge = f"✅ {status.title()}"
            else:
                status_badge = f"• {status}"
            
            with st.expander(f"{ticket_id} | {priority_color} {priority} | {uid}"):
                st.markdown(f"**User:** {uid}")
                st.markdown(f"**Summary:** {summary}")
                st.markdown(f"**Category:** {category}")
                st.markdown(f"**Priority:** {priority_color} {priority}")
                st.markdown(f"**Status:** {status_badge}")
                st.caption(f"Created: {created}")
                
                # Admin action: Change status
                new_status = st.selectbox(
                    "Change status",
                    ["Open", "Resolved", "Closed"],
                    index=["Open", "Resolved", "Closed"].index(status) if status in ["Open", "Resolved", "Closed"] else 0,
                    key=f"status_{ticket_id}",
                    label_visibility="collapsed",
                )
                
                if st.button(f"Update Status", key=f"update_{ticket_id}"):
                    # Update the ticket status in DB
                    import sqlite3
                    conn = sqlite3.connect("helpdesk.db")
                    c = conn.cursor()
                    c.execute(
                        "UPDATE tickets SET status=? WHERE ticket_id=?",
                        (new_status, ticket_id),
                    )
                    conn.commit()
                    conn.close()
                    st.rerun()
    else:
        st.info("No tickets match the current filters.")
    
    # --- Recent Conversations ---
    st.sidebar.markdown("### 💬 Recent Conversations")
    
    # Show recent activity
    if st.session_state.messages:
        recent = st.session_state.messages[-5:]  # Last 5 messages
        for msg in recent:
            role = msg["role"]
            # Truncate content if too long
            content = msg["content"][:50] + "..." if len(msg["content"]) > 50 else msg["content"]
            with st.sidebar.expander(f"{role}: {content}"):
                pass


# ---------------------------------------------------------------------------
# Main Application Flow
# ---------------------------------------------------------------------------

def main():
    """Main entry point for the Streamlit app."""
    init_session_state()
    init_db()  # Initialize SQLite DB
    
    # Sidebar navigation
    if not st.session_state.logged_in:
        login_page()
    elif st.session_state.page == "login":
        login_page()
    elif st.session_state.page == "dashboard":
        # Determine user role based on uid
        uid = st.session_state.user_uid
        
        # Admin UIDs (for demo - in production, check admin flag in DB)
        admin_uids = ["support"]  # You can add more admin accounts
        
        if uid in admin_uids:
            admin_dashboard()
        else:
            user_dashboard()
    
    # Debug info (hidden)
    with st.sidebar.expander("Debug Info"):
        st.write(f"Logged in: {st.session_state.logged_in}")
        st.write(f"User UID: {st.session_state.user_uid}")
        st.write(f"Page: {st.session_state.page}")


if __name__ == "__main__":
    main()