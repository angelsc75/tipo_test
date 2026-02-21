"""Configuración del frontend."""
import os
import streamlit as st

if "API_URL" in st.secrets:
    API_URL = st.secrets["API_URL"]
else:
    API_URL = os.getenv("API_URL", "http://localhost:8000")