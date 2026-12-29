import streamlit as st
import quiz
import database

supabase = database.get_supabase_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"]
)

st.write("URL:", st.secrets["SUPABASE_URL"])

categories = database.get_categories(supabase)

st.write(categories)