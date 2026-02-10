"""Página de confirmación para finalizar test."""

import streamlit as st
import requests
from config import API_URL
from utils.session import cambiar_pagina


def pagina_confirmar_finalizar():
    st.title("Finalizar test")
    
    preguntas = st.session_state.get('preguntas', [])
    respuestas = st.session_state.get('respuestas', {})
    
    total = len(preguntas)
    respondidas = len(respuestas)
    sin_responder = total - respondidas
    
    if sin_responder > 0:
        st.warning(f"⚠️ Tienes {sin_responder} preguntas sin responder.")
        st.write("¿Seguro que quieres finalizar?")
    else:
        st.success("✅ Has respondido todas las preguntas.")
        st.write("¿Quieres enviar tus respuestas?")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Volver al test", use_container_width=True):
            cambiar_pagina("hacer_test")
            st.rerun()
    
    with col2:
        if st.button("Finalizar y ver resultados", use_container_width=True, type="primary"):
            _enviar_respuestas()


def _enviar_respuestas():
    """Envía las respuestas al servidor."""
    sesion_id = st.session_state.get('sesion_test')
    respuestas = st.session_state.get('respuestas', {})
    usuario_id = st.session_state.usuario['id']
    
    # Enviar cada respuesta
    for pregunta_id, opcion_idx in respuestas.items():
        response = requests.post(
            f"{API_URL}/tests/responder",
            params={
                "sesion_id": sesion_id,
                "usuario_id": usuario_id
            },
            json={
                "pregunta_id": pregunta_id,
                "opcion_elegida": opcion_idx,
                "tiempo_respuesta": 0
            }
        )
        # Debug: ver si falla
        if response.status_code != 200:
            st.error(f"Error al guardar respuesta: {response.status_code} - {response.text}")
    
    # Finalizar test
    response = requests.post(f"{API_URL}/tests/finalizar", params={"sesion_id": sesion_id})
    
    if response.status_code == 200:
        st.session_state.resultado = response.json()
        cambiar_pagina("resultados")
        st.rerun()
    else:
        st.error("Error al finalizar el test")