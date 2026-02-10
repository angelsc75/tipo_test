"""Página de selección de test."""

import streamlit as st
import requests
from datetime import datetime
from config import API_URL
from utils.session import cambiar_pagina


def pagina_seleccionar_test():
    st.title("Seleccionar test")
    
    # Obtener temario del usuario
    temario_id = st.session_state.usuario.get('temario_id')
    temario_nombre = st.session_state.usuario.get('temario_nombre', 'Tu temario')
    
    st.info(f"📚 Temario: **{temario_nombre}**")
    
    if not temario_id:
        st.error("No tienes un temario asignado. Contacta con el administrador.")
        return
    
    # Tipo de test
    tipo_test = st.radio(
        "Tipo de test",
        ["Test de un tema", "Test de un bloque", "🎯 Simulacro de examen"],
        horizontal=True
    )
    
    if tipo_test == "🎯 Simulacro de examen":
        _mostrar_simulacro(temario_id)
        return
    
    # Obtener bloques del temario del usuario
    response_bloques = requests.get(f"{API_URL}/tests/temarios/{temario_id}/bloques")
    
    if response_bloques.status_code != 200:
        st.error("Error al cargar los bloques")
        return
    
    bloques = response_bloques.json()
    
    if not bloques:
        st.warning("Este temario no tiene bloques")
        return
    
    # Seleccionar bloque
    bloque_opciones = {f"Bloque {b['numero']}: {b['nombre']}": b['id'] for b in bloques}
    bloque_seleccionado = st.selectbox("Selecciona un bloque", list(bloque_opciones.keys()))
    bloque_id = bloque_opciones[bloque_seleccionado]
    
    tema_id = None
    if tipo_test == "Test de un tema":
        # Obtener temas del bloque
        response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque_id}/temas")
        
        if response_temas.status_code != 200:
            st.error("Error al cargar los temas")
            return
        
        temas = response_temas.json()
        
        if temas:
            tema_opciones = {f"Tema {t['numero']}: {t['titulo'][:50]}...": t['id'] for t in temas}
            tema_seleccionado = st.selectbox("Selecciona un tema", list(tema_opciones.keys()))
            tema_id = tema_opciones[tema_seleccionado]
        else:
            st.warning("Este bloque no tiene temas")
            return
    
    # Configuración
    st.subheader("Configuración")
    num_preguntas = st.slider("Número de preguntas", min_value=5, max_value=30, value=10)
    
    _mostrar_botones_test(tipo_test, tema_id, bloque_id, None, num_preguntas)


def _mostrar_simulacro(temario_id):
    """Muestra la opción de simulacro de examen."""
    # Obtener configuración del examen
    response_config = requests.get(f"{API_URL}/tests/temarios/{temario_id}/config-examen")
    
    if response_config.status_code == 200:
        config = response_config.json().get('config_examen')
        if config:
            st.write(f"**Total preguntas:** {config.get('total_preguntas')}")
            st.write("**Distribución:**")
            for d in config.get('distribucion', []):
                st.write(f"  - Bloque {d['bloque_num']}: {d['preguntas']} preguntas")
        else:
            st.warning("Este temario no tiene configuración de examen")
            return
    else:
        st.error("Error al obtener configuración del examen")
        return
    
    _mostrar_botones_test("simulacro", None, None, temario_id, None)


def _mostrar_botones_test(tipo_test, tema_id, bloque_id, temario_id, num_preguntas):
    """Muestra los botones para iniciar test."""
    col1, col2 = st.columns(2)
    
    with col1:
        boton_texto = "Comenzar simulacro" if tipo_test == "simulacro" else "Comenzar test"
        if st.button(boton_texto, use_container_width=True, type="primary"):
            _iniciar_test(tipo_test, tema_id, bloque_id, temario_id, num_preguntas)
    
    with col2:
        if st.button("Volver al menú", use_container_width=True):
            cambiar_pagina("menu")
            st.rerun()


def _iniciar_test(tipo_test, tema_id, bloque_id, temario_id, num_preguntas):
    """Inicia el test con los parámetros dados."""
    payload = {}
    
    if tipo_test == "simulacro":
        payload["temario_id"] = temario_id
    elif tipo_test == "Test de un tema":
        payload["tema_id"] = tema_id
        payload["config"] = {"num_preguntas": num_preguntas, "num_opciones": 4}
    else:
        payload["bloque_id"] = bloque_id
        payload["config"] = {"num_preguntas": num_preguntas, "num_opciones": 4}
    
    response = requests.post(
        f"{API_URL}/tests/iniciar",
        params={"usuario_id": st.session_state.usuario['id']},
        json=payload
    )
    
    if response.status_code == 200:
        data = response.json()
        st.session_state.sesion_test = data['sesion_id']
        st.session_state.preguntas = data['preguntas']
        st.session_state.pregunta_actual = 0
        st.session_state.respuestas = {}
        st.session_state.tiempo_inicio = datetime.now()
        cambiar_pagina("hacer_test")
        st.rerun()
    else:
        try:
            error_detail = response.json().get('detail', 'Error desconocido')
        except:
            error_detail = f"Error {response.status_code}"
        st.error(f"Error al iniciar el test: {error_detail}")