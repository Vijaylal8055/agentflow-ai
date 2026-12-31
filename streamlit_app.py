import streamlit as st

from backend.core.config import Settings
from backend.core.demo_service import create_streamlit_service
from backend.core.models import DocumentInput, WorkflowError
from backend.core.service import ConflictError, NotFoundError

st.set_page_config(page_title="AgentFlow AI", page_icon="🔄", layout="wide")
st.title("AgentFlow AI")
st.caption("Autonomous Multi-Agent Workflow Automation Platform")
st.info("Public demo · Plans, notes, and results are shared in this workspace. Use sample data only.")


@st.cache_resource
def get_service(cache_revision: str):
    settings = Settings()
    try:
        cloud_url = st.secrets.get("DATABASE_URL", "")
        groq_key = st.secrets.get("GROQ_API_KEY", "")
        groq_model = st.secrets.get("GROQ_MODEL", "")
    except FileNotFoundError:
        cloud_url, groq_key, groq_model = "", "", ""
    groq_key = groq_key or settings.groq_api_key
    groq_model = groq_model or settings.groq_model or "openai/gpt-oss-20b"
    settings = settings.model_copy(update={
        "database_url": cloud_url or settings.database_url,
        "database_schema": "agentflow_streamlit_demo",
        "groq_api_key": groq_key,
        "groq_model": groq_model,
        "demo_mode": not bool(groq_key),
    })
    return create_streamlit_service(settings), bool(settings.database_url), bool(groq_key)


try:
    service, using_postgres, using_groq = get_service("brief-metadata-v2")
except Exception:
    st.error("The database could not be opened. Check the deployment's database configuration.")
    st.stop()

st.caption("Storage: Supabase PostgreSQL" if using_postgres else "Storage: local SQLite · cloud data may be temporary")
if using_groq:
    st.info("Live Groq inference is enabled. Generating a plan sends your instruction to Groq. Approving a run sends selected notes to Groq. Use sample data only.")
else:
    st.caption("Inference: demo mode · configure GROQ_API_KEY in Streamlit Secrets to enable Groq.")
workflow_tab, notes_tab = st.tabs(["Workflows", "Project notes"])

with workflow_tab:
    with st.form("new_workflow"):
        instruction = st.text_area(
            "Task instruction", "Summarize the project launch notes, progress, and risks into a brief.",
            max_chars=4000,
        )
        submitted = st.form_submit_button("Generate plan")
    if submitted:
        if not instruction.strip():
            st.warning("Enter an instruction first.")
        else:
            try:
                flow = service.create(instruction.strip())
                st.session_state["selected"] = flow.id
            except WorkflowError as exc:
                st.error(str(exc))

    history = service.store.history()
    if history:
        ids = [flow.id for flow in history]
        selected = st.selectbox(
            "Workflow history", ids,
            index=ids.index(st.session_state["selected"]) if st.session_state.get("selected") in ids else 0,
            format_func=lambda key: next(
                f"{flow.instruction[:70]} · {flow.state.replace('_', ' ')}" for flow in history if flow.id == key
            ),
        )
        flow = service.get(selected)
        st.subheader("Workflow details")
        st.write("Status:", flow.state.replace("_", " ").title())
        for step in flow.plan.steps:
            st.write(f"**{step.type.title()}** — {step.description}")
        if flow.state == "awaiting_approval":
            approve, reject = st.columns(2)
            if approve.button("Approve and run"):
                try:
                    service.approve(flow.id)
                    st.rerun()
                except (ConflictError, NotFoundError) as exc:
                    st.error(str(exc))
            if reject.button("Reject"):
                try:
                    service.reject(flow.id)
                    st.rerun()
                except (ConflictError, NotFoundError) as exc:
                    st.error(str(exc))
        if flow.error:
            st.error(flow.error)
        if flow.result:
            st.subheader("Structured brief")
            provider = getattr(flow.result, "provider", None)
            model = getattr(flow.result, "model", None)
            if provider:
                st.caption("Inference provider: " + provider.title())
                if model:
                    st.caption("Requested model: " + model)
            else:
                st.caption("Inference provider and model were not recorded for this older brief.")
            st.write(flow.result.summary)
            st.write("**Key points**")
            for point in flow.result.key_points:
                st.write("- " + point)
            st.write("**Sources**")
            titles = {doc.id: doc.title for doc in service.store.documents()}
            for source in flow.result.source_ids:
                st.write("- " + titles.get(source, source))
    else:
        st.write("Generate a plan to start a workflow.")

with notes_tab:
    with st.form("new_note"):
        title = st.text_input("Note title", max_chars=200)
        body = st.text_area("Note text", max_chars=20000)
        save = st.form_submit_button("Save note")
    if save:
        if title.strip() and body.strip():
            service.store.add_document(DocumentInput(title=title, text=body))
            st.success("Note saved.")
        else:
            st.warning("Enter a title and note text.")
    for doc in service.store.documents():
        st.markdown("**" + doc.title + "**")
        st.write(doc.text)
