import os
import streamlit as st
from dotenv import load_dotenv

from prompts import PROMPT_TECHNIQUES, build_full_system_prompt
from security import SecurityGuard
from api import call_openrouter_api

load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY", "").strip()

# 1. PAGE SETUP
st.set_page_config(page_title="PrepPulse AI", page_icon="🎯", layout="wide")

# 2. SESSION STATE INITIALIZATION
if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_cost" not in st.session_state:
    st.session_state.total_cost = 0.0
if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0
if "session_active" not in st.session_state:
    st.session_state.session_active = False

# 3. SIDEBAR CONTROLS
with st.sidebar:
    st.title("Evaluator Control Panel")
    if api_key:
        st.success("🔑 Key loaded from `.env`", icon="✅")
    else:
        st.error("⚠️ Key missing in `.env`")
        api_key = st.text_input("Enter Key", type="password")

    st.divider()
    st.subheader("⚙️ Model Hyperparameters")
    
    # FIXED: Replaced invalid gpt-5 model strings with valid OpenRouter model IDs
    selected_model = st.selectbox(
        "Select Model", 
        [
            "openai/gpt-4o-mini",
            "openai/gpt-4o",
            "anthropic/claude-3.5-sonnet",
            "meta-llama/llama-3.3-70b-instruct",
            "deepseek/deepseek-chat"
        ]
    )
    temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.05)
    max_tokens = st.slider("Max Output Tokens", 150, 2000, 600, 50)

    st.divider()
    st.subheader("🧪 Prompt Engineering")
    chosen_technique = st.selectbox("Prompt Technique", list(PROMPT_TECHNIQUES.keys()))
    custom_system_instructions = st.text_area("System Prompt", value=PROMPT_TECHNIQUES[chosen_technique], height=140)

    st.divider()
    st.subheader("📊 Session Analytics")
    col_a, col_b = st.columns(2)
    col_a.metric("Tokens", f"{st.session_state.total_tokens:,}")
    col_b.metric("Cost", f"${st.session_state.total_cost:.5f}")

    if st.button("🔄 Reset Session", use_container_width=True):
        st.session_state.messages = []
        st.session_state.total_cost = 0.0
        st.session_state.total_tokens = 0
        st.session_state.session_active = False
        st.rerun()

# 4. MAIN INTERFACE
st.title("🎯 PrepPulse: AI Mock Interviewer")

with st.expander("📋 Target Position Setup", expanded=not st.session_state.session_active):
    col_role, col_level = st.columns([2, 1])
    target_role = col_role.text_input("Target Role", value="Full Stack Software Engineer")
    seniority = col_level.selectbox("Seniority Level", ["Entry-Level", "Mid-Level", "Senior", "Lead"])
    job_description = st.text_area("Job Description (Optional)", placeholder="Paste JD requirements...", height=100)

    if st.button("🚀 Start Interview", type="primary"):
        if not api_key:
            st.error("Missing OpenRouter API Key in `.env` or sidebar.")
        else:
            system_prompt = build_full_system_prompt(custom_system_instructions, target_role, seniority, job_description)
            st.session_state.messages = [{"role": "system", "content": system_prompt}]
            st.session_state.session_active = True
            
            with st.spinner("Initializing interviewer..."):
                reply, cost, usage = call_openrouter_api(api_key, selected_model, st.session_state.messages, temperature, max_tokens)
                
                # Defensive check: Ensure non-None response
                if reply and isinstance(reply, str) and reply.strip() and reply.strip() != "None":
                    safe_reply = reply
                else:
                    safe_reply = "Error: Model returned an empty response. Please check your API key or model availability."
                
                # Calculate total tokens safely
                prompt_tokens = usage.get("prompt_tokens", 0) if isinstance(usage, dict) else 0
                completion_tokens = usage.get("completion_tokens", 0) if isinstance(usage, dict) else 0
                total_tokens = usage.get("total_tokens", prompt_tokens + completion_tokens) if isinstance(usage, dict) else 0

                st.session_state.messages.append({"role": "assistant", "content": safe_reply})
                st.session_state.total_cost += cost
                st.session_state.total_tokens += total_tokens
            st.rerun()

st.divider()

# 5. DISPLAY CHAT HISTORY
for msg in st.session_state.messages:
    if msg.get("role") != "system":
        content = msg.get("content")
        safe_content = str(content) if (content and str(content).strip() != "None") else "*(Empty response recorded)*"
        with st.chat_message(msg["role"]):
            st.markdown(safe_content)

# 6. CHAT INPUT PROCESSING
if st.session_state.session_active:
    if candidate_input := st.chat_input("Type your answer..."):
        is_valid, error_msg = SecurityGuard.validate_input(candidate_input)
        if not is_valid:
            st.warning(f"⚠️ {error_msg}")
        else:
            # Append user message to state first
            st.session_state.messages.append({"role": "user", "content": candidate_input})
            
            with st.chat_message("user"):
                st.markdown(candidate_input)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    reply, cost, usage = call_openrouter_api(api_key, selected_model, st.session_state.messages, temperature, max_tokens)
                    
                    # Defensive check: Ensure non-None string before rendering
                    if reply and isinstance(reply, str) and reply.strip() and reply.strip() != "None":
                        safe_reply = reply
                    else:
                        safe_reply = "Error: Model returned an empty response."
                    
                    st.markdown(safe_reply)

            # Extract usage metrics safely
            prompt_tokens = usage.get("prompt_tokens", 0) if isinstance(usage, dict) else 0
            completion_tokens = usage.get("completion_tokens", 0) if isinstance(usage, dict) else 0
            total_tokens = usage.get("total_tokens", prompt_tokens + completion_tokens) if isinstance(usage, dict) else 0

            # Append assistant reply to history and update metrics
            st.session_state.messages.append({"role": "assistant", "content": safe_reply})
            st.session_state.total_cost += cost
            st.session_state.total_tokens += total_tokens
            st.rerun()