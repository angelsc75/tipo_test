"""Página de registro."""

import streamlit as st
import requests
from config import API_URL
from utils.session import cambiar_pagina


def pagina_registro():
    st.title("Registro")
    
    nombre = st.text_input("Nombre")
    email = st.text_input("Email")
    password = st.text_input("Contraseña", type="password")
    
    # Selector de temario (no requerido para admin)
    response_temarios = requests.get(f"{API_URL}/tests/temarios")
    temarios_opciones = {"Selecciona tu oposición": None}
    if response_temarios.status_code == 200:
        for t in response_temarios.json():
            temarios_opciones[t['nombre']] = t['id']
    
    temario_seleccionado = st.selectbox(
        "¿Qué oposición preparas?",
        list(temarios_opciones.keys())
    )
    temario_id = temarios_opciones[temario_seleccionado]
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Registrarse", use_container_width=True):
            if nombre and email and password:
                # Admin no necesita temario
                if email != "admin@admin.com" and not temario_id:
                    st.warning("Selecciona una oposición")
                    return
                
                payload = {
                    "nombre": nombre,
                    "email": email,
                    "password": password
                }
                if temario_id:
                    payload["temario_id"] = temario_id
                
                response = requests.post(
                    f"{API_URL}/users/registro",
                    json=payload
                )
                if response.status_code == 201:
                    st.success("Registro exitoso. Ya puedes iniciar sesión.")
                    cambiar_pagina("login")
                    st.rerun()
                else:
                    try:
                        error = response.json().get('detail', 'Error en el registro')
                    except:
                        error = "Error en el registro"
                    st.error(error)
            else:
                st.warning("Completa todos los campos")
    
    with col2:
        if st.button("Volver", use_container_width=True):
            cambiar_pagina("inicio")
            st.rerun()