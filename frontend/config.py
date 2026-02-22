"""Configuración del frontend."""
import os

try:
    import streamlit as st
    API_URL = st.secrets["API_URL"]
except:
    API_URL = os.getenv("API_URL", "http://localhost:8000")