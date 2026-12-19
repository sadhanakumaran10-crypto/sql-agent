
import streamlit as st
import pandas as pd
import time
from agent.agent import answer_with_repair, needs_clarification
from agent.upload import save_uploaded_database
import os
import hashlib

LIMIT = 10

st.set_page_config(
    page_title="QueryPilot | AI SQL Agent",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- CUSTOM DESIGN --------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0b1020;
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background: #11182b;
    border-right: 1px solid #26324a;
}

[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

.hero {
    padding: 32px;
    border: 1px solid #293653;
    border-radius: 18px;
    background: linear-gradient(120deg, #182440, #25204a);
    margin-bottom: 28px;
}

.hero h1 {
    font-size: 36px;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 8px;
}

.hero p {
    color: #b8c4dc;
    font-size: 15px;
}

.eyebrow {
    color: #a78bfa;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.section-title {
    color: #e2e8f0;
    font-size: 19px;
    font-weight: 700;
    margin: 24px 0 12px;
}

.metric-card {
    background: #151f35;
    border: 1px solid #293653;
    border-radius: 13px;
    padding: 18px;
    margin-bottom: 12px;
}

.metric-label {
    color: #94a3b8;
    font-size: 12px;
}

.metric-value {
    color: #ffffff;
    font-size: 25px;
    font-weight: 800;
    margin-top: 5px;
}

div.stButton > button {
    background: linear-gradient(90deg, #7c3aed, #6366f1);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 24px;
    font-weight: 700;
    min-height: 44px;
    width: 100%;
}

div.stButton > button:hover {
    background: linear-gradient(90deg, #6d28d9, #4f46e5);
    color: white;
    border: none;
}

div[data-testid="stTextInput"] input {
    background: #151f35;
    color: white;
    border: 1px solid #35415d;
    border-radius: 10px;
}

div[data-testid="stSelectbox"] > div > div {
    background: #151f35;
    border-color: #35415d;
    color: white;
}
/* Dropdown menu dark theme */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
ul[data-testid="stSelectboxVirtualDropdown"] {
    background-color: #151f35 !important;
}

div[data-baseweb="menu"] {
    background-color: #151f35 !important;
}

li[role="option"] {
    background-color: #151f35 !important;
    color: #e2e8f0 !important;
}

li[role="option"]:hover {
    background-color: #25204a !important;
    color: #ffffff !important;
}

/* Dropdown selected text */
div[data-baseweb="select"] span {
    color: #e2e8f0 !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #293653;
    border-radius: 12px;
    overflow: hidden;
}

div[data-testid="stExpander"] {
    background: #151f35;
    border: 1px solid #293653;
    border-radius: 10px;
}

hr {
    border-color: #293653;
}

.footer {
    color: #64748b;
    text-align: center;
    font-size: 12px;
    padding: 25px 0;
}
/* Fix Streamlit three-dot menu in light mode */

/* ===== SIDEBAR BUTTON FIX ===== */

[data-testid="collapsedControl"] button {
    background-color: #7c3aed !important;
    color: #ffffff !important;
    border: 1px solid #a78bfa !important;
    border-radius: 8px !important;
}

[data-testid="collapsedControl"] button svg {
    color: #ffffff !important;
    fill: #ffffff !important;
}

/* ===== QUESTION INPUT FIX ===== */

.stTextInput input {
    color: #ffffff !important;
    caret-color: #ffffff !important;
}

.stTextInput input::placeholder {
    color: #cbd5e1 !important;
    opacity: 1 !important;
}

/* ===== THREE-DOT TOOLBAR FIX ===== */

[data-testid="stToolbar"] {
    background: #0b1020 !important;
}

[data-testid="stToolbar"] button {
    background: #151f35 !important;
    color: #ffffff !important;
    border: 1px solid #35415d !important;
    box-shadow: none !important;
}

[data-testid="stToolbar"] button:hover {
    background: #25204a !important;
    border-color: #7c3aed !important;
}

[data-testid="stToolbar"] svg {
    color: #ffffff !important;
    fill: #ffffff !important;
}

/* ===== DEPLOY BUTTON FIX ===== */

[data-testid="stDeployButton"] {
    background: #151f35 !important;
    color: #ffffff !important;
    border: 1px solid #35415d !important;
    border-radius: 8px !important;
}

[data-testid="stDeployButton"] button {
    color: #ffffff !important;
    background: transparent !important;
}
/* Reduce empty space above the welcome box */
[data-testid="stMainBlockContainer"] {
    padding-top: 2.5rem !important;
}
</style>
""", unsafe_allow_html=True)

# -------------------- SESSION STATE --------------------

if 'count' not in st.session_state:
    st.session_state.count = 0

if 'history' not in st.session_state:
    st.session_state.history = []

# -------------------- SIDEBAR --------------------

# -------------------- SIDEBAR --------------------

with st.sidebar:
    st.markdown("## ✦ QueryPilot")
    st.caption("AI-powered database assistant")
    st.divider()

    st.markdown("### DATABASE")

    database_choice = st.selectbox(
        "Choose your workspace",
        [
            "Chinook (Music Store)",
            "Northwind (Orders & Products)",
            "Upload your own database"
        ]
    )
    selected_database = database_choice
    if selected_database != "Upload your own database":
        old_path = st.session_state.get("uploaded_db_path")

        if old_path and os.path.exists(old_path):
            os.remove(old_path)

        st.session_state.pop("uploaded_db_path", None)
        st.session_state.pop("uploaded_file_hash", None)
        st.session_state.pop("uploaded_filename", None)

    db_path = None
    if database_choice != "Upload your own database":
        old_path = st.session_state.get("uploaded_db_path")

        if old_path and os.path.exists(old_path):
            try:
                os.remove(old_path)
            except OSError:
                pass

        st.session_state.pop("uploaded_db_path", None)
        st.session_state.pop("uploaded_file_hash", None)
        st.session_state.pop("uploaded_filename", None)

    if database_choice == "Chinook (Music Store)":
        db_path = "data/chinook.db"
        database_description = "Music store customers, artists, albums and invoices"

    elif database_choice == "Northwind (Orders & Products)":
        db_path = "data/northwind.db"
        database_description = "Orders, customers, products and suppliers"

    else:
        database_description = "Upload your own SQLite database"

        uploaded_file = st.file_uploader(
            "Choose a SQLite database",
            type=["db", "sqlite", "sqlite3"],
            help="Maximum file size: 25 MB.",
            key="custom_database_uploader"
        )

        if uploaded_file is not None:
            try:
                file_hash = hashlib.sha256(
                    uploaded_file.getvalue()
                ).hexdigest()

                if st.session_state.get("uploaded_file_hash") != file_hash:
                    new_db_path = save_uploaded_database(uploaded_file)

                    old_path = st.session_state.get("uploaded_db_path")

                    st.session_state.uploaded_db_path = new_db_path
                    st.session_state.uploaded_file_hash = file_hash
                    st.session_state.uploaded_filename = uploaded_file.name

                    if old_path and os.path.exists(old_path):
                        os.remove(old_path)

                db_path = st.session_state.uploaded_db_path
                database_choice = f"Uploaded: {uploaded_file.name}"

                st.success("Database uploaded and validated!")

            except Exception as e:
                st.error(f"Upload failed: {e}")

    st.caption(database_description)

    st.divider()
    st.markdown("### SESSION USAGE")

    remaining = max(0, LIMIT - st.session_state.count)
    st.progress(st.session_state.count / LIMIT)
    st.markdown(f"**{remaining}** questions remaining")

    st.divider()
    st.caption("Powered by Gemini AI")
    st.caption("Demo environment · Sample databases only")


# -------------------- WELCOME SCREEN --------------------

if not st.session_state.history:
    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #151f35, #211d46);
        border: 1px solid #35415d;
        border-radius: 16px;
        padding: 25px;
        margin-top: 5px;
        margin-bottom: 30px;
    ">
        <h3 style="color: #ffffff;">Welcome to QueryPilot ✦</h3>
        <p style="color: #b8c4dc;">
            Your AI-powered database assistant. Ask questions in plain English
            and let AI turn them into SQL queries.
        </p>
        <p style="color: #a78bfa;">
            ✦ Explore your data &nbsp; · &nbsp;
            ✦ Generate SQL &nbsp; · &nbsp;
            ✦ View results instantly
        </p>
        <p style="color: #94a3b8; margin-bottom: 0;">
            Enter a question above to get started.
        </p>
    </div>
    """, unsafe_allow_html=True)

# -------------------- OVERVIEW --------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">ACTIVE DATABASE</div>
        <div class="metric-value" style="font-size:17px;">{database_choice}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">QUESTIONS USED</div>
        <div class="metric-value">{st.session_state.count}/{LIMIT}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">QUERIES THIS SESSION</div>
        <div class="metric-value">{len(st.session_state.history)}</div>
    </div>
    """, unsafe_allow_html=True)


# -------------------- QUESTION INPUT --------------------

st.markdown('<div class="section-title">✦ Ask your database</div>',
            unsafe_allow_html=True)

st.caption("Write your question in plain English. The AI will generate and execute SQL.")
with st.expander("💡 Try these example questions"):
    if database_choice == 'Chinook (Music Store)':
        examples = [
            "How many customers are there?",
            "Show the first 5 products",
            "Which artists have the most albums?",
            "Find the total revenue"
        ]
    else:
        examples = [
            "How many orders are there?",
            "Show the first 5 products",
            "Which customers placed the most orders?",
            "What are the 5 most expensive products?"
        ]

    for example in examples:
        st.write("•", example)
with st.form("query_form"):
    q = st.text_input(
        "Your question",
        placeholder="e.g. Show me the top 5 customers by total spending",
        label_visibility="collapsed",
        key="user_question"
    )

    ask_clicked = st.form_submit_button(
        "✦ Generate & Run SQL",
        type="primary",
        use_container_width=True
    )



# -------------------- QUERY EXECUTION --------------------

# -------------------- QUERY EXECUTION --------------------

if ask_clicked:
    if not q.strip():
        st.warning("Please enter a question first.")
    elif db_path is None:
        st.warning("Please upload a valid database before asking a question.")
    elif st.session_state.count >= LIMIT:
        st.warning("Demo limit reached for this session.")
    

    else:
        st.session_state.count += 1
        start_time = time.perf_counter()

        with st.spinner("Understanding your question and generating SQL..."):
            try:
                ask_back = needs_clarification(q, db_path=db_path)

                if ask_back:
                    st.info("Could you clarify? " + ask_back)

                else:
                    out = answer_with_repair(q, db_path=db_path)
                    elapsed_time = time.perf_counter() - start_time

                    tab_results, tab_sql, tab_steps = st.tabs([
                        "📊 Results",
                        "💻 Generated SQL",
                        "🤖 Agent Steps"
                    ])

                    with tab_results:
                        if out.get('ok'):
                            st.success("Query executed successfully")

                            result_df = pd.DataFrame(
                                out['rows'],
                                columns=out['columns']
                            )

                            result_col1, result_col2, result_col3 = st.columns(3)

                            with result_col1:
                                st.metric("Rows returned", len(result_df))

                            with result_col2:
                                st.metric("Columns", len(result_df.columns))

                            with result_col3:
                                st.metric("Execution Time", f"{elapsed_time:.2f}s")

                            st.markdown("#### Query results")

                            st.dataframe(
                                result_df,
                                use_container_width=True,
                                hide_index=True
                            )

                            st.download_button(
                                label="⬇ Download Results as CSV",
                                data=result_df.to_csv(index=False).encode("utf-8"),
                                file_name="querypilot_results.csv",
                                mime="text/csv"
                            )

                            if out.get('truncated'):
                                st.info("Showing the first 200 rows only.")

                            st.session_state.history.append(q)

                        else:
                            st.error(out.get('error', 'Query failed.'))

                    with tab_sql:
                        st.markdown("### Generated SQL")
                        st.code(out['sql'], language='sql')
                        st.caption(
                            "SQL generated by Gemini and checked by your safety guard."
                        )

                    
                    with tab_steps:
                        st.markdown("### 🤖 AI Self-Repair Process")
                        st.caption("Follow how QueryPilot generated and refined its SQL query.")

                        attempts = out.get('attempts', [])

                        if attempts:
                            for i, attempt in enumerate(attempts, start=1):
                                with st.expander(f"Attempt {i}", expanded=(i == len(attempts))):
                                    st.json(attempt)

                            if out.get('ok'):
                                st.success("QueryPilot successfully executed the query.")
                            else:
                                st.error("QueryPilot could not execute the query successfully.")

                        else:
                            st.info("No repair attempts were recorded for this query.")


            except Exception as e:
                st.error(f"Error: {e}")
                st.exception(e)



# -------------------- HISTORY --------------------

# -------------------- HISTORY --------------------

if st.session_state.history:
    history_col1, history_col2 = st.columns([4, 1])

    with history_col1:
        st.markdown(
            '<div class="section-title">🕘 Recent Questions</div>',
            unsafe_allow_html=True
        )

    with history_col2:
        if st.button("Clear History"):
            st.session_state.history = []
            st.rerun()

    recent_questions = list(reversed(st.session_state.history[-5:]))

    for index, item in enumerate(recent_questions, start=1):
        st.markdown(
            f"""
            <div style="
                background: #151f35;
                border: 1px solid #293653;
                border-radius: 10px;
                padding: 14px 18px;
                margin-bottom: 10px;
                display: flex;
                gap: 14px;
                align-items: center;
            ">
                <span style="color: #a78bfa; font-weight: 800;">
                    {index:02d}
                </span>
                <span style="color: #e2e8f0;">{item}</span>
            </div>
            """,
            unsafe_allow_html=True
        )


# -------------------- FOOTER --------------------

st.markdown("""
<div class="footer">
    QueryPilot · AI Text-to-SQL Agent · Built with Streamlit
    <br>
    Turning natural language into insights.
</div>
""", unsafe_allow_html=True)

