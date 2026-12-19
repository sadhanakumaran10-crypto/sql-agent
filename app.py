
import streamlit as st
import pandas as pd
from agent.agent import answer_with_repair, needs_clarification

LIMIT = 10  # questions per visitor session, protects your API quota

st.title('Text-to-SQL Agent')

database_choice = st.selectbox(
    'Choose a database',
    ['Chinook (Music Store)', 'Northwind (Orders & Products)']
)

if database_choice == 'Chinook (Music Store)':
    db_path = 'data/chinook.db'
else:
    db_path = 'data/northwind.db'

st.caption(f'Ask questions about the {database_choice} database in plain English.')

if 'count' not in st.session_state:
    st.session_state.count = 0

q = st.text_input('Your question')

if st.button('Ask') and q:
    if st.session_state.count >= LIMIT:
        st.warning('Demo limit reached for this session.')
        st.stop()

    st.session_state.count += 1

    try:
        ask_back = needs_clarification(q, db_path=db_path)

        if ask_back:
            st.info('Can you clarify? ' + ask_back)
            st.stop()

        out = answer_with_repair(q, db_path=db_path)

    except Exception as e:
        st.error(f'Error: {e}')
        st.exception(e)
        st.stop()

    st.subheader('Generated SQL')
    st.code(out['sql'], language='sql')

    if out.get('ok'):
        st.dataframe(pd.DataFrame(out['rows'], columns=out['columns']))

        if out.get('truncated'):
            st.info('Showing the first 200 rows only.')
    else:
        st.error(out.get('error', 'Query failed.'))

    with st.expander('Attempts (shows the self-repair loop)'):
        st.json(out.get('attempts', []))
