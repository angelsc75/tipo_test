"""Página de hacer test."""

import streamlit as st
from utils.session import cambiar_pagina


def pagina_hacer_test():
    preguntas = st.session_state.get('preguntas', [])
    pregunta_actual = st.session_state.get('pregunta_actual', 0)
    
    if not preguntas:
        st.error("No hay preguntas cargadas")
        cambiar_pagina("menu")
        st.rerun()
        return
    
    total = len(preguntas)
    pregunta = preguntas[pregunta_actual]
    
    # Barra de progreso
    st.progress((pregunta_actual + 1) / total)
    st.write(f"Pregunta {pregunta_actual + 1} de {total}")
    
    # Mostrar pregunta
    st.subheader(pregunta['enunciado'])
    
    # Opciones
    opciones = pregunta.get('opciones', [])
    opciones_texto = [f"{chr(97 + i)}) {op['texto']}" for i, op in enumerate(opciones)]
    
    # Obtener respuesta previa si existe
    respuesta_previa = st.session_state.respuestas.get(pregunta['id'])
    index_previo = respuesta_previa if respuesta_previa is not None else None
    
    respuesta = st.radio(
        "Selecciona una opción:",
        range(len(opciones_texto)),
        format_func=lambda i: opciones_texto[i],
        index=index_previo,
        key=f"pregunta_{pregunta['id']}"
    )
    
    # Guardar respuesta
    if respuesta is not None:
        st.session_state.respuestas[pregunta['id']] = respuesta
    
    # Navegación
    st.write("")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if pregunta_actual > 0:
            if st.button("← Anterior", use_container_width=True):
                st.session_state.pregunta_actual -= 1
                st.rerun()
    
    with col2:
        respondidas = len(st.session_state.respuestas)
        st.write(f"Respondidas: {respondidas}/{total}")
    
    with col3:
        if pregunta_actual < total - 1:
            if st.button("Siguiente →", use_container_width=True):
                st.session_state.pregunta_actual += 1
                st.rerun()
        else:
            if st.button("Finalizar", use_container_width=True, type="primary"):
                cambiar_pagina("confirmar_finalizar")
                st.rerun()