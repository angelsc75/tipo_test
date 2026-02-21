"""Configuración del frontend."""
import os




try:
    import streamlit as st
    API_URL = st.secrets.get("API_URL", "http://localhost:8000")
except:
    API_URL = os.getenv("API_URL", "http://localhost:8000")

print(f"DEBUG API_URL: {API_URL}")