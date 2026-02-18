"""Pestaña de estadísticas."""

import streamlit as st
import requests
from config import API_URL


def pagina_admin_estadisticas():
    """Estadísticas generales."""
    st.subheader("Estadísticas generales")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        response = requests.get(f"{API_URL}/admin/preguntas/filtrar", params={"estado": "pendiente"})
        if response.status_code == 200:
            st.metric("Pendientes", len(response.json()))
    
    with col2:
        response = requests.get(f"{API_URL}/admin/preguntas/filtrar", params={"estado": "aprobada"})
        if response.status_code == 200:
            st.metric("Aprobadas", len(response.json()))
    
    with col3:
        response = requests.get(f"{API_URL}/admin/reportes", params={"estado": "pendiente"})
        if response.status_code == 200:
            st.metric("Reportes pendientes", len(response.json()))
    
    with col4:
        response = requests.get(f"{API_URL}/tests/temarios")
        if response.status_code == 200:
            st.metric("Temarios", len(response.json()))
    
    st.divider()
    
    # Estadísticas por temario
    st.write("### Preguntas por temario")
    
    response_temarios = requests.get(f"{API_URL}/tests/temarios")
    if response_temarios.status_code == 200:
        for temario in response_temarios.json():
            response = requests.get(f"{API_URL}/admin/temarios/{temario['id']}")
            if response.status_code == 200:
                data = response.json()
                stats = data.get('estadisticas', {})
                st.write(f"**{temario['nombre']}**")
                st.write(f"  - Bloques: {stats.get('num_bloques', 0)}, Temas: {stats.get('num_temas', 0)}")
                st.write(f"  - Preguntas: {stats.get('num_preguntas', 0)} (activas: {stats.get('num_preguntas_activas', 0)})")