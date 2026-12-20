import streamlit as st

from bridge_it_core import BridgeItAssistant


st.set_page_config(page_title="Bridge-It | Contextual Study Companion", page_icon="🌉", layout="wide")


@st.cache_resource
def get_assistant():
    return BridgeItAssistant()


def initialise_session():
    if "active_user_id" not in st.session_state:
        st.session_state.active_user_id = None
    if "messages" not in st.session_state:
        st.session_state.messages = []


initialise_session()
assistant = get_assistant()

st.title("🌉 Bridge-It")
st.subheader("Contextual Study Companion")
st.caption("Create your learner profile once, then chat with a personalized study assistant.")

with st.sidebar:
    st.header("1. Learner profile")
    st.write("Create a new profile or resume one saved on this computer.")

    with st.form("profile_form", clear_on_submit=False):
        profile_id = st.text_input("Profile ID", value="demo_user", help="Use the same ID to return to this profile.")
        profile_name = st.text_input("Name", value="Riya")
        profile_role = st.selectbox("Role", ["Student", "Parent", "Counselor"])
        profile_goal = st.text_input("Current goal", value="Complete my data science assignment")
        profile_screen = st.text_input("Current screen", value="Assignment dashboard")
        profile_course = st.text_input("Course", value="Intro to Data Science")
        create_profile = st.form_submit_button("Create / save profile", type="primary")

    if create_profile:
        if not profile_id.strip() or not profile_name.strip():
            st.error("Profile ID and name are required.")
        else:
            assistant.create_user(profile_id, profile_name, profile_role, profile_goal, profile_screen, profile_course)
            st.session_state.active_user_id = profile_id.strip()
            st.session_state.messages = []
            st.success("Profile created. Chat is now unlocked.")
            st.rerun()

    if assistant.has_user(profile_id):
        if st.button("Resume this profile"):
            st.session_state.active_user_id = profile_id.strip()
            st.session_state.messages = []
            st.rerun()

    if st.session_state.active_user_id:
        st.divider()
        st.success(f"Active profile: {st.session_state.active_user_id}")
        if st.button("Switch profile"):
            st.session_state.active_user_id = None
            st.session_state.messages = []
            st.rerun()

    st.divider()
    st.header("2. Add course material")
    upload = st.file_uploader("Upload .txt, .md, or .pdf", type=["txt", "md", "pdf"])
    if upload and st.button("Index document"):
        if not st.session_state.active_user_id:
            st.warning("Create or resume a profile before adding course material.")
        else:
            if upload.name.lower().endswith(".pdf"):
                from pypdf import PdfReader
                text = "\n".join(page.extract_text() or "" for page in PdfReader(upload).pages)
            else:
                text = upload.getvalue().decode("utf-8", errors="ignore")
            assistant.add_knowledge(text)
            st.success(f"Indexed {upload.name}.")

if not st.session_state.active_user_id:
    st.info("👈 Start in the sidebar by creating or resuming a learner profile.")
    st.subheader("How Bridge-It works")
    st.markdown(
        "1. Create your learner profile.\n"
        "2. Add optional course material.\n"
        "3. Ask questions in the personalized chat.\n"
        "4. Expand **Course material used** to see the source snippets."
    )
    st.stop()

st.subheader(f"Chatting as {st.session_state.active_user_id}")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask about your course or assignment...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Connecting your profile to the course material..."):
            result = assistant.ask(st.session_state.active_user_id, question, include_baseline=False)
        st.markdown(result["response"])
        if result["sources"]:
            with st.expander("Course material used"):
                for source in result["sources"]:
                    st.markdown(f"- {source}")
        st.session_state.messages.append({"role": "assistant", "content": result["response"]})
