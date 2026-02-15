"""Página de login."""

import streamlit as st
import requests
from config import API_URL
from utils.session import cambiar_pagina


def pagina_login():
    st.title("Iniciar sesión")
    
    email = st.text_input("Email")
    password = st.text_input("Contraseña", type="password")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Entrar", use_container_width=True):
            if email and password:
                response = requests.post(
                    f"{API_URL}/users/login",
                    json={"email": email, "password": password}
                )
                if response.status_code == 200:
                    usuario = response.json()
                    st.session_state.usuario = usuario
                    cambiar_pagina("menu")
                    st.rerun()
                else:
                    st.error("Email o contraseña incorrectos")
            else:
                st.warning("Completa todos los campos")
    
    with col2:
        if st.button("Volver", use_container_width=True):
            cambiar_pagina("inicio")
            st.rerun()