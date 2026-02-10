"""Página de resultados del test."""

import streamlit as st
import requests
from config import API_URL
from utils.session import cambiar_pagina, resetear_test


def pagina_resultados():
    st.title("📊 Resultados")
    
    resultado = st.session_state.get('resultado', {})
    
    puntuacion = resultado.get('puntuacion', 0)
    correctas = resultado.get('correctas', 0)
    total = resultado.get('total_preguntas', 0)
    
    # Mostrar puntuación con color
    if puntuacion >= 70:
        st.success(f"## 🎉 ¡Muy bien! {puntuacion:.1f}%")
    elif puntuacion >= 50:
        st.warning(f"## 📈 Vas por buen camino: {puntuacion:.1f}%")
    else:
        st.error(f"## 💪 Sigue practicando: {puntuacion:.1f}%")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Correctas", correctas)
    
    with col2:
        st.metric("Incorrectas", total - correctas)
    
    with col3:
        st.metric("Total", total)
    
    # Mostrar revisión de preguntas
    st.divider()
    st.subheader("Revisión de preguntas")
    
    preguntas = st.session_state.get('preguntas', [])
    respuestas_usuario = st.session_state.get('respuestas', {})
    
    for i, pregunta in enumerate(preguntas, 1):
        pregunta_id = pregunta['id']
        opcion_usuario = respuestas_usuario.get(pregunta_id)
        
        # Obtener detalle completo de la pregunta
        response = requests.get(f"{API_URL}/admin/pregunta/{pregunta_id}")
        
        if response.status_code == 200:
            pregunta_completa = response.json()
            opciones = pregunta_completa.get('opciones', [])
            explicacion = pregunta_completa.get('explicacion', '')
            
            # Encontrar respuesta correcta
            respuesta_correcta_idx = None
            for idx, op in enumerate(opciones):
                if op.get('correcta'):
                    respuesta_correcta_idx = idx
                    break
            
            es_correcta = opcion_usuario == respuesta_correcta_idx
            
            # Mostrar pregunta
            with st.expander(
                f"{'✅' if es_correcta else '❌'} Pregunta {i}: {pregunta['enunciado'][:60]}...",
                expanded=not es_correcta
            ):
                st.write(f"**{pregunta['enunciado']}**")
                st.write("")
                
                for idx, op in enumerate(opciones):
                    letra = chr(97 + idx)
                    texto = op.get('texto', '')
                    
                    if idx == respuesta_correcta_idx and idx == opcion_usuario:
                        st.write(f"✅ {letra}) {texto} ← Tu respuesta (correcta)")
                    elif idx == respuesta_correcta_idx:
                        st.write(f"✅ {letra}) {texto} ← Respuesta correcta")
                    elif idx == opcion_usuario:
                        st.write(f"❌ {letra}) {texto} ← Tu respuesta")
                    else:
                        st.write(f"⚪ {letra}) {texto}")
                
                if not es_correcta and explicacion:
                    st.info(f"**Explicación:** {explicacion}")
                
                # Botón para reportar error
                st.write("")
                with st.popover("🚩 Reportar error"):
                    comentario = st.text_area(
                        "¿Qué error has detectado?",
                        key=f"comentario_{pregunta_id}",
                        placeholder="Ej: La respuesta correcta está mal, el artículo citado no es correcto..."
                    )
                    if st.button("Enviar reporte", key=f"reportar_{pregunta_id}"):
                        response = requests.post(
                            f"{API_URL}/tests/reportar",
                            params={
                                "pregunta_id": pregunta_id,
                                "usuario_id": st.session_state.usuario['id'],
                                "comentario": comentario if comentario else None
                            }
                        )
                        if response.status_code == 200:
                            st.success("Reporte enviado. ¡Gracias!")
                        else:
                            st.error("Error al enviar el reporte")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Hacer otro test", use_container_width=True, type="primary"):
            resetear_test()
            cambiar_pagina("seleccionar_test")
            st.rerun()
    
    with col2:
        if st.button("Volver al menú", use_container_width=True):
            resetear_test()
            cambiar_pagina("menu")
            st.rerun()