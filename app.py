import streamlit as st
import pandas as pd
import os
import google.generativeai as genai

# ============================
#  Gemini Setup
# ============================

def init_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("❌ Missing GOOGLE_API_KEY environment variable.")
    genai.configure(api_key=api_key)


# ============================
#  Import SQL Generation + MySQL Runner
# ============================
from nl_to_sql import ask_gemini_for_sql, run_nl_query, init_gemini as _ignore


# ============================
#  STREAMLIT UI
# ============================

st.set_page_config(page_title="FashionBI", page_icon="👕", layout="wide")
st.title("👕 FashionDB — BI Agent")

# Sidebar
st.sidebar.header("ℹ️ About")
st.sidebar.write("""
A minimal Conversational BI Agent for the `fashiondb` MySQL database.

Shows ONLY:
- SQL Results  
- SQL Used  

Charts & summaries are removed.
""")
st.sidebar.info("Lightweight mode enabled.")

user_input = st.text_input("Ask a question about stock, discounts, brands, etc:")
submit = st.button("Ask")


# ============================
#  MAIN LOGIC
# ============================

if submit and user_input.strip():

    # Generate SQL using Gemini
    with st.spinner("Generating SQL..."):
        sql_query = ask_gemini_for_sql(user_input, table_info_text="")

    # Execute SQL
    with st.spinner("Running SQL..."):
        try:
            rows, final_sql = run_nl_query(user_input)
            success = True
        except Exception as e:
            success = False
            st.error(f"❌ SQL Execution Error:\n{e}")

    if success:
        df = pd.DataFrame(rows)

        # ================
        #  SQL RESULT ONLY
        # ================
        st.subheader("📊 SQL Result")
        st.dataframe(df)

        # ================
        #  SQL USED
        # ================
        st.subheader("🧾 SQL Used")
        with st.expander("View SQL"):
            st.code(final_sql, language="sql")
