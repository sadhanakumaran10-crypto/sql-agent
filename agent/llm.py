
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
key = os.environ.get('GEMINI_API_KEY')
if not key:
    import streamlit as st
    key = st.secrets['GEMINI_API_KEY']

client = genai.Client(api_key=key)
MODEL = os.environ.get('GEMINI_MODEL', 'gemini-2.5-flash')

def ask(prompt):
    return client.models.generate_content(model=MODEL, contents=prompt).text
