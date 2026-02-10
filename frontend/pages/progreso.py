"""Página de progreso del usuario."""

import streamlit as st
import requests
import pandas as pd
from config import API_URL
from utils.session import cambiar_pagina


def pagina_progreso():
    st.title("📊 Mi progreso")
    
    usuario_id = st.session_state.usuario['id']
    temario_id = st.session_state.usuario.get('temario_id')
    temario_nombre = st.session_state.usuario.get('temario_nombre', 'Tu temario')
    
    # Estadísticas generales
    response = requests.get(f"{API_URL}/users/{usuario_id}/estadisticas")
    
    if response.status_code == 200:
        stats = response.json()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Tests completados", stats.get('total_tests', 0))
        
        with col2:
            st.metric("Preguntas respondidas", stats.get('total_respuestas', 0))
        
        with col3:
            st.metric("% Acierto global", f"{stats.get('porcentaje_acierto', 0)}%")
    
    st.divider()
    
    if not temario_id:
        st.warning("No tienes un temario asignado")
        return
    
    # Tabs para diferentes vistas
    tab1, tab2, tab3, tab4 = st.tabs(["📚 Por tema", "📦 Por bloque", "🎯 Temario", "📈 Evolución"])
    
    # Obtener datos comunes
    response_bloques = requests.get(f"{API_URL}/tests/temarios/{temario_id}/bloques")
    if response_bloques.status_code != 200:
        st.error("Error al cargar bloques")
        return
    bloques = response_bloques.json()
    
    response_stats = requests.get(f"{API_URL}/tests/estadisticas/{usuario_id}")
    stats_por_tema = {}
    if response_stats.status_code == 200:
        for stat in response_stats.json():
            stats_por_tema[stat['tema_id']] = stat
    
    with tab1:
        _mostrar_por_tema(bloques, stats_por_tema)
    
    with tab2:
        _mostrar_por_bloque(bloques, stats_por_tema)
    
    with tab3:
        _mostrar_temario(bloques, stats_por_tema, temario_nombre)
    
    with tab4:
        _mostrar_evolucion(usuario_id)
    
    st.divider()
    
    if st.button("Volver al menú", use_container_width=True):
        cambiar_pagina("menu")
        st.rerun()


def _mostrar_por_tema(bloques, stats_por_tema):
    """Muestra el rendimiento por tema."""
    st.subheader("Rendimiento por tema")
    
    for bloque in sorted(bloques, key=lambda b: b['numero']):
        st.write(f"### Bloque {bloque['numero']}: {bloque['nombre']}")
        
        response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque['id']}/temas")
        if response_temas.status_code != 200:
            continue
        
        temas = response_temas.json()
        
        for tema in sorted(temas, key=lambda t: t['numero']):
            stat = stats_por_tema.get(tema['id'])
            
            if stat and stat.get('total_respuestas', 0) > 0:
                porcentaje = stat.get('porcentaje', 0)
                total = stat.get('total_respuestas', 0)
                correctas = stat.get('correctas', 0)
                
                if porcentaje >= 70:
                    icono = "✅"
                elif porcentaje >= 50:
                    icono = "📈"
                else:
                    icono = "📚"
                
                st.write(f"{icono} **Tema {tema['numero']}:** {tema['titulo'][:50]}... ({correctas}/{total} - {porcentaje:.0f}%)")
            else:
                st.write(f"⚪ **Tema {tema['numero']}:** {tema['titulo'][:50]}... (Sin datos)")


def _mostrar_por_bloque(bloques, stats_por_tema):
    """Muestra el rendimiento por bloque."""
    st.subheader("Rendimiento por bloque")
    
    for bloque in sorted(bloques, key=lambda b: b['numero']):
        response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque['id']}/temas")
        if response_temas.status_code != 200:
            continue
        
        temas = response_temas.json()
        
        # Agregar estadísticas del bloque
        total_bloque = 0
        correctas_bloque = 0
        
        for tema in temas:
            stat = stats_por_tema.get(tema['id'])
            if stat:
                total_bloque += stat.get('total_respuestas', 0)
                correctas_bloque += stat.get('correctas', 0)
        
        if total_bloque > 0:
            porcentaje_bloque = (correctas_bloque / total_bloque) * 100
            
            if porcentaje_bloque >= 70:
                icono = "✅"
            elif porcentaje_bloque >= 50:
                icono = "📈"
            else:
                icono = "📚"
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"{icono} **Bloque {bloque['numero']}:** {bloque['nombre']}")
            with col2:
                st.write(f"{correctas_bloque}/{total_bloque} ({porcentaje_bloque:.0f}%)")
            
            st.progress(porcentaje_bloque / 100)
        else:
            st.write(f"⚪ **Bloque {bloque['numero']}:** {bloque['nombre']} (Sin datos)")
        
        st.write("")


def _mostrar_temario(bloques, stats_por_tema, temario_nombre):
    """Muestra el resumen del temario completo."""
    st.subheader(f"Resumen: {temario_nombre}")
    
    total_temario = 0
    correctas_temario = 0
    temas_con_datos = 0
    temas_total = 0
    
    for bloque in bloques:
        response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque['id']}/temas")
        if response_temas.status_code != 200:
            continue
        
        temas = response_temas.json()
        temas_total += len(temas)
        
        for tema in temas:
            stat = stats_por_tema.get(tema['id'])
            if stat and stat.get('total_respuestas', 0) > 0:
                total_temario += stat.get('total_respuestas', 0)
                correctas_temario += stat.get('correctas', 0)
                temas_con_datos += 1
    
    if total_temario > 0:
        porcentaje_temario = (correctas_temario / total_temario) * 100
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Respuestas correctas", f"{correctas_temario}/{total_temario}")
        
        with col2:
            st.metric("% Acierto", f"{porcentaje_temario:.1f}%")
        
        with col3:
            st.metric("Temas practicados", f"{temas_con_datos}/{temas_total}")
        
        st.write("")
        st.write("**Progreso global:**")
        st.progress(porcentaje_temario / 100)
        
        if porcentaje_temario >= 70:
            st.success("🎉 ¡Excelente progreso! Sigue así.")
        elif porcentaje_temario >= 50:
            st.info("📈 Vas por buen camino. ¡A por el 70%!")
        else:
            st.warning("💪 Sigue practicando. ¡Tú puedes!")
    else:
        st.info("Aún no has respondido preguntas. ¡Empieza un test!")


def _mostrar_evolucion(usuario_id):
    """Muestra la evolución temporal."""
    st.subheader("Evolución temporal")
    
    response_evolucion = requests.get(f"{API_URL}/tests/estadisticas/{usuario_id}/evolucion")
    
    if response_evolucion.status_code == 200:
        datos = response_evolucion.json()
        
        if datos and len(datos) > 0:
            df = pd.DataFrame(datos)
            df['fecha'] = pd.to_datetime(df['fecha'])
            df = df.sort_values('fecha')
            
            st.write("**% de acierto por día**")
            st.line_chart(df.set_index('fecha')['porcentaje'])
            
            st.write("**Preguntas respondidas por día**")
            st.bar_chart(df.set_index('fecha')['total_respuestas'])
        else:
            st.info("No hay datos suficientes para mostrar la evolución.")
    else:
        st.info("No hay datos de evolución disponibles.")