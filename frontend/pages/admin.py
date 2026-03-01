"""Página de administración - Router principal."""

import streamlit as st
from utils.session import cambiar_pagina
from pages.admin_generar import pagina_generar_preguntas
from pages.admin_gestionar import pagina_gestionar_preguntas
from pages.admin_reportes import pagina_admin_reportes
from pages.admin_estadisticas import pagina_admin_estadisticas
from pages.admin_config_examen import pagina_config_examen


def pagina_admin():
    st.title("🔧 Panel de Administración")
    
    # Verificar si es admin
    if not st.session_state.usuario.get('is_admin', False):
        st.warning("Acceso solo para administradores")
        if st.button("Volver al menú"):
            cambiar_pagina("menu")
            st.rerun()
        return
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📝 Generar Preguntas", 
        "✏️ Gestionar Preguntas", 
        "🎯 Config. Examen",
        "🚩 Reportes", 
        "📊 Estadísticas"
    ])
    
    with tab1:
        pagina_generar_preguntas()
    
    with tab2:
        pagina_gestionar_preguntas()
    
    with tab3:
        pagina_config_examen()
    
    with tab4:
        pagina_admin_reportes()
    
    with tab5:
        pagina_admin_estadisticas()
    
    st.divider()
    if st.button("Volver al menú"):
        cambiar_pagina("menu")
        st.rerun()