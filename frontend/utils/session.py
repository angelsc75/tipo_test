"""Gestión de sesión y navegación."""

import streamlit as st


def inicializar_sesion():
    """Inicializa las variables de sesión."""
    if 'pagina' not in st.session_state:
        st.session_state.pagina = 'inicio'
    if 'usuario' not in st.session_state:
        st.session_state.usuario = None


def cambiar_pagina(pagina: str):
    """Cambia la página actual."""
    st.session_state.pagina = pagina


def cerrar_sesion():
    """Cierra la sesión del usuario."""
    st.session_state.usuario = None
    st.session_state.pagina = 'inicio'
    resetear_test()


def resetear_test():
    """Resetea las variables del test."""
    keys_to_reset = [
        'sesion_test', 'preguntas', 'pregunta_actual', 
        'respuestas', 'tiempo_inicio', 'resultado'
    ]
    for key in keys_to_reset:
        if key in st.session_state:
            del st.session_state[key]