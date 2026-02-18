"""Pestaña de reportes."""

import streamlit as st
import requests
from config import API_URL


def pagina_admin_reportes():
    """Gestión de reportes."""
    st.subheader("Reportes de usuarios")
    
    estado = st.selectbox("Filtrar por estado", ["pendiente", "revisado", "resuelto"])
    
    response = requests.get(f"{API_URL}/admin/reportes", params={"estado": estado})
    
    if response.status_code != 200:
        st.error("Error al cargar reportes")
        return
    
    reportes = response.json()
    
    if not reportes:
        st.info(f"No hay reportes con estado '{estado}'")
        return
    
    st.write(f"**{len(reportes)} reportes**")
    
    for r in reportes:
        with st.expander(f"Reporte #{r['id']} - Pregunta {r['pregunta_id']}"):
            st.write(f"**Pregunta:** {r.get('enunciado', 'N/A')}")
            st.write(f"**Usuario ID:** {r['usuario_id']}")
            st.write(f"**Fecha:** {r['created_at'][:10]}")
            st.write(f"**Comentario:** {r.get('comentario') or 'Sin comentario'}")
            
            if st.button("✅ Marcar resuelto", key=f"resolver_{r['id']}"):
                requests.patch(f"{API_URL}/admin/reportes/{r['id']}/resolver")
                st.rerun()