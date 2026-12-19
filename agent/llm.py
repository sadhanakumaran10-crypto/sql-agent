
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

key = os.environ.get('GEMINI_API_KEY')

if not key:
    import streamlit as st
    key = st.secrets['GEMINI_API_KEY']

client = genai.Client(api_key=key)

try:
    import streamlit as st
    MODEL = st.secrets.get(
        'GEMINI_MODEL',
        os.environ.get('GEMINI_MODEL', 'gemini-3.5-flash-lite')
    )
except Exception:
    MODEL = os.environ.get('GEMINI_MODEL', 'gemini-3.5-flash-lite')



def ask(prompt):
    max_attempts = 4

    for attempt in range(max_attempts):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt
            )
            return response.text

        except errors.ServerError as e:
            if e.code != 503 or attempt == max_attempts - 1:
                raise

            wait_time = 2 ** (attempt + 1)

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_time} seconds... "
                f"(Attempt {attempt + 1}/{max_attempts})"
            )

            time.sleep(wait_time)
