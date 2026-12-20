import streamlit as st
import pandas as pd
import time
from agent.agent import answer_with_repair, needs_clarification
from agent.upload import save_uploaded_database
import os
import hashlib

LIMIT = 10

st.set_page_config(
    page_title="SanaSQL | AI SQL Agent",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -------------------- DESIGN SYSTEM --------------------

THEMES = {
    "dark": {
        "background": "#0B1020",
        "surface": "#151F35",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "border": "#293653",
        "accent": "#8B5CF6",
        "hero": "linear-gradient(120deg, #151F35, #25204A)"
    }
}

colors = THEMES["dark"]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {{
    --app-bg: {colors["background"]};
    --surface: {colors["surface"]};
    --text: {colors["text"]};
    --muted: {colors["muted"]};
    --border: {colors["border"]};
    --accent: {colors["accent"]};
}}

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
}}

.stApp {{
    background: var(--app-bg);
    color: var(--text);
}}

[data-testid="stSidebar"] {{
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}}

[data-testid="stSidebar"] * {{
    color: var(--text);
}}

[data-testid="stTextInput"] input {{
    background: var(--surface) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
}}

[data-testid="stTextInput"] input::placeholder {{
    color: var(--muted) !important;
    opacity: 1;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] {{
    background: var(--surface) !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    box-shadow: none !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] * {{
    background-color: transparent !important;
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] svg {{
    color: var(--text) !important;
    fill: none !important;
    stroke: var(--text) !important;
    stroke-width: 2.5px !important;
    opacity: 1 !important;
}}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] svg {{
    background: transparent !important;
    background-color: transparent !important;
    box-shadow: none !important;
    border: none !important;
}}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] [role="presentation"] {{
    background: transparent !important;
    box-shadow: none !important;
    border: none !important;
}}
[data-testid="stSidebar"] [data-testid="stSelectbox"] svg path {{
    fill: none !important;
    stroke: var(--text) !important;
    stroke-width: 2.5px !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div > div > div {{
    background: var(--surface) !important;
    background-color: var(--surface) !important;
}}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [role="combobox"] {{
    background: var(--surface) !important;
    color: var(--text) !important;
}}

[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="popover"] ul {{
    background-color: var(--surface) !important;
}}

[data-baseweb="popover"] li,
[data-baseweb="popover"] li * {{
    background-color: transparent !important;
    color: var(--text) !important;
}}

[data-baseweb="popover"] li:hover,
[data-baseweb="popover"] li[aria-selected="true"] {{
    background-color: rgba(139, 92, 246, 0.16) !important;
}}

[data-testid="stAlert"] {{
    background: var(--surface) !important;
    border-color: var(--border) !important;
}}

[data-testid="stAlert"] * {{
    color: var(--text) !important;
}}

[data-testid="stHeader"] {{
    background: var(--app-bg) !important;
}}

h1, h2, h3, h4, p, label {{
    color: var(--text);
}}

.hero {{
    background: {colors["hero"]};
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 28px;
    margin-bottom: 24px;
}}

.section-title {{
    color: var(--text);
    font-size: 19px;
    font-weight: 700;
    margin: 24px 0 12px;
}}

.metric-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 18px;
    margin-bottom: 12px;
}}

.metric-label {{
    color: var(--muted);
    font-size: 12px;
}}

.metric-value {{
    color: var(--text);
    font-size: 25px;
    font-weight: 800;
    margin-top: 5px;
}}

div.stButton > button {{
    background: var(--accent);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}}

div.stButton > button:hover {{
    filter: brightness(1.1);
    color: white;
}}

[data-testid="stDataFrame"],
[data-testid="stExpander"] {{
    border: 1px solid var(--border);
    border-radius: 12px;
}}

hr {{
    border-color: var(--border);
}}

.footer {{
    color: var(--muted);
    text-align: center;
    font-size: 12px;
    padding: 25px 0;
}}

[data-testid="stMainBlockContainer"] {{
    padding-top: 3rem;
}}

/* Sidebar open/close controls */

[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapsedControl"] button,
[data-testid="stExpandSidebarButton"] {{
    background: transparent !important;
    border: none !important;
    border-radius: 999px !important;
    box-shadow: none !important;
    color: var(--text) !important;
    opacity: 1 !important;
}}

[data-testid="stSidebarCollapseButton"] button:hover,
[data-testid="stSidebarCollapsedControl"] button:hover,
[data-testid="stExpandSidebarButton"]:hover {{
    background: rgba(139, 92, 246, 0.16) !important;
}}

[data-testid="stSidebarCollapseButton"] button:focus-visible,
[data-testid="stSidebarCollapsedControl"] button:focus-visible,
[data-testid="stExpandSidebarButton"]:focus-visible {{
    outline: 2px solid var(--accent) !important;
    outline-offset: 2px;
}}

[data-testid="stSidebarCollapseButton"] *,
[data-testid="stSidebarCollapsedControl"] *,
[data-testid="stExpandSidebarButton"] * {{
    color: var(--text) !important;
    opacity: 1 !important;
}}

[data-testid="stSidebarCollapseButton"] svg,
[data-testid="stSidebarCollapsedControl"] svg,
[data-testid="stExpandSidebarButton"] svg {{
    fill: currentColor !important;
}}

</style>
""", unsafe_allow_html=True)


# -------------------- SESSION STATE --------------------

if "count" not in st.session_state:
    st.session_state.count = 0

if "history" not in st.session_state:
    st.session_state.history = []


# -------------------- SIDEBAR --------------------

with st.sidebar:

    # NEW LOGO AND BRANDING
    logo_col, name_col = st.columns([1, 3])

    with logo_col:
        st.image("assets/sanasql_logo.png", width=65)

    with name_col:
        st.markdown("""
        <div style="padding-top:5px;">
            <div style="font-size:23px; font-weight:800; color:#F1F5F9;">
                SanaSQL
            </div>
            <div style="font-size:11px; color:#94A3B8;">
                AI Database Assistant
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.markdown("""
    <div style="
        font-size:11px;
        font-weight:800;
        letter-spacing:1.5px;
        color:#A78BFA;
        margin:8px 0 10px 0;">
        🗄️ YOUR WORKSPACE
    </div>
    """, unsafe_allow_html=True)

    database_choice = st.selectbox(
        "Choose your workspace",
        [
            "Chinook (Music Store)",
            "Northwind (Orders & Products)",
            "Upload your own database"
        ]
    )

    db_path = None

    # Clean up an uploaded database when switching to a sample database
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
        database_description = (
            "Music store customers, artists, albums and invoices"
        )

    elif database_choice == "Northwind (Orders & Products)":
        db_path = "data/northwind.db"
        database_description = (
            "Orders, customers, products and suppliers"
        )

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
                        try:
                            os.remove(old_path)
                        except OSError:
                            pass

                db_path = st.session_state.uploaded_db_path
                database_choice = f"Uploaded: {uploaded_file.name}"

                st.success("Database uploaded and validated!")

            except Exception as e:
                st.error(f"Upload failed: {e}")

    st.markdown(
        f"""
        <div style="
            background:#0B1020;
            border:1px solid #293653;
            border-radius:9px;
            padding:10px 12px;
            margin-top:8px;
            font-size:11px;
            color:#94A3B8;
            line-height:1.5;">
            ✦ {database_description}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("""
    <div style="
        font-size:11px;
        font-weight:800;
        letter-spacing:1.5px;
        color:#A78BFA;
        margin-bottom:12px;">
        📊 SESSION USAGE
    </div>
    """, unsafe_allow_html=True)

    remaining = max(0, LIMIT - st.session_state.count)

    st.markdown(
        f"""
        <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
            <span style="font-size:12px; color:#94A3B8;">Questions remaining</span>
            <span style="font-size:13px; font-weight:700; color:#F1F5F9;">
                {remaining}/{LIMIT}
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.progress(min(st.session_state.count / LIMIT, 1.0))

    # HOW SANASQL WORKS

    st.divider()

    with st.expander("⚙️ How SanaSQL Works"):
        st.markdown("""
        **01 · Understand**

        AI understands your question.

        **02 · Generate SQL**

        Converts English into SQL.

        **03 · Validate**

        Checks SQL for safety.

        **04 · Execute**

        Runs the query on your database.

        **05 · Self-Repair**

        Fixes errors and retries.
        """)

    # POWERFUL FEATURES

    with st.expander("✦ Powerful Features"):
        st.markdown("""
        **🤖 AI-Powered SQL**

        Convert plain English into SQL queries.

        **🔄 Self-Repair Agent**

        Automatically detects errors and retries queries.

        **🛡️ SQL Safety**

        Read-only execution with SELECT-only validation.

        **📂 Database Upload**

        Upload and explore your own SQLite databases.
        """)

    st.divider()

    st.caption("Powered by Gemini AI")
    st.caption("Demo environment · Sample databases only")


# -------------------- WELCOME SCREEN --------------------

if not st.session_state.history:

    st.markdown(f"""
    <div style="
        background: {colors['hero']};
        border: 1px solid {colors['border']};
        border-radius: 16px;
        padding: 25px;
        margin-top: 5px;
        margin-bottom: 30px;
    ">
        <h3 style="color: {colors['text']};">Welcome to SanaSQL ✦</h3>
        <p style="color: {colors['muted']};">
            Your AI-powered database assistant. Ask questions in plain English
            and let AI turn them into SQL queries.
        </p>
        <p style="color: {colors['accent']};">
            ✦ Explore your data &nbsp; · &nbsp;
            ✦ Generate SQL &nbsp; · &nbsp;
            ✦ View results instantly
        </p>
        <p style="color: {colors['muted']}; margin-bottom: 0;">
            Enter a question below to get started.
        </p>
    </div>
    """, unsafe_allow_html=True)


# -------------------- MAIN WORKSPACE --------------------

main_col, side_col = st.columns([2.2, 1])

# LEFT: ASK YOUR DATABASE

with main_col:

    st.markdown(
        '<div class="section-title" style="text-align:center;">✦ Ask your database</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Write your question in plain English. Let AI turn it into SQL."
    )

    with st.expander("💡 Try these example questions"):

        if database_choice == "Chinook (Music Store)":
            examples = [
                "How many customers are there?",
                "Show the first 5 tracks",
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
            if st.button(
                example,
                key=f"example_{example}",
                use_container_width=True
            ):
                st.session_state.user_question = example
                st.rerun()

    with st.form("query_form"):

        q = st.text_input(
            "Your question",
            placeholder="Ask anything about your database...",
            label_visibility="collapsed",
            key="user_question"
        )

        ask_clicked = st.form_submit_button(
            "✦ Generate & Run SQL",
            type="primary",
            use_container_width=True
        )


# RIGHT: OVERVIEW METRICS

with side_col:

    st.markdown(
        '<div class="section-title">📊 Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">ACTIVE DATABASE</div>
        <div class="metric-value" style="font-size:17px;">{database_choice}</div>
    </div>

    <div class="metric-card">
        <div class="metric-label">QUESTIONS USED</div>
        <div class="metric-value">{st.session_state.count}/{LIMIT}</div>
    </div>

    <div class="metric-card">
        <div class="metric-label">QUERIES THIS SESSION</div>
        <div class="metric-value">{st.session_state.count}</div>
    </div>
    """, unsafe_allow_html=True)


# -------------------- QUERY EXECUTION AND RESULTS --------------------

if ask_clicked:

    if not q.strip():
        st.warning("Please enter a question first.")

    elif db_path is None:
        st.warning(
            "Please upload a valid database before asking a question."
        )

    elif st.session_state.count >= LIMIT:
        st.warning("Demo limit reached for this session.")

    else:

        st.session_state.count += 1
        start_time = time.perf_counter()

        with st.spinner(
            "Understanding your question and generating SQL..."
        ):

            try:
                ask_back = needs_clarification(
                    q,
                    db_path=db_path
                )

                if ask_back:
                    st.info("Could you clarify? " + ask_back)

                else:
                    out = answer_with_repair(
                        q,
                        db_path=db_path
                    )

                    elapsed_time = time.perf_counter() - start_time

                    tab_results, tab_sql, tab_steps = st.tabs([
                        "📊 Results",
                        "💻 Generated SQL",
                        "🤖 Agent Steps"
                    ])

                    with tab_results:

                        if out.get("ok"):

                            st.success("Query executed successfully")

                            result_df = pd.DataFrame(
                                out["rows"],
                                columns=out["columns"]
                            )

                            result_col1, result_col2, result_col3 = st.columns(3)

                            with result_col1:
                                st.metric(
                                    "Rows returned",
                                    len(result_df)
                                )

                            with result_col2:
                                st.metric(
                                    "Columns",
                                    len(result_df.columns)
                                )

                            with result_col3:
                                st.metric(
                                    "Execution Time",
                                    f"{elapsed_time:.2f}s"
                                )

                            st.markdown("#### Query results")

                            st.dataframe(
                                result_df,
                                use_container_width=True,
                                hide_index=True
                            )

                            st.download_button(
                                label="⬇ Download Results as CSV",
                                data=result_df.to_csv(
                                    index=False
                                ).encode("utf-8"),
                                file_name="sanasql_results.csv",
                                mime="text/csv"
                            )

                            if out.get("truncated"):
                                st.info(
                                    "Showing the first 200 rows only."
                                )

                            st.session_state.history.append(q)

                        else:
                            st.error(
                                out.get("error", "Query failed.")
                            )

                    with tab_sql:

                        st.markdown("### Generated SQL")

                        st.code(
                            out["sql"],
                            language="sql"
                        )

                        st.caption(
                            "SQL generated by Gemini and checked by your safety guard."
                        )

                    with tab_steps:

                        st.markdown("### 🤖 AI Self-Repair Process")

                        st.caption(
                            "Follow how SanaSQL generated and refined its SQL query."
                        )

                        attempts = out.get("attempts", [])

                        if attempts:

                            for i, attempt in enumerate(
                                attempts,
                                start=1
                            ):
                                with st.expander(
                                    f"Attempt {i}",
                                    expanded=(i == len(attempts))
                                ):
                                    st.json(attempt)

                            if out.get("ok"):
                                st.success(
                                    "SanaSQL successfully executed the query."
                                )
                            else:
                                st.error(
                                    "SanaSQL could not execute the query successfully."
                                )

                        else:
                            st.info(
                                "No repair attempts were recorded for this query."
                            )

            except Exception as e:
                st.error(f"Error: {e}")
                st.exception(e)


# -------------------- RECENT QUESTIONS --------------------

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

    recent_questions = list(
        reversed(st.session_state.history[-5:])
    )

    for index, item in enumerate(
        recent_questions,
        start=1
    ):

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
    SanaSQL · AI Text-to-SQL Agent · Built with Streamlit
    <br>
    Turning natural language into insights.
</div>
""", unsafe_allow_html=True)