"""Página de menú principal."""

import streamlit as st
from utils.session import cambiar_pagina, cerrar_sesion


def pagina_menu():
    st.title(f"Hola, {st.session_state.usuario['nombre']}")
    
    is_admin = st.session_state.usuario.get('is_admin', False)
    temario_nombre = st.session_state.usuario.get('temario_nombre', '')
    
    if is_admin:
        st.info("🔧 **Modo Administrador** - Acceso completo")
    elif temario_nombre:
        st.info(f"📚 Preparando: **{temario_nombre}**")
    
    st.write("¿Qué quieres hacer?")
    
    if not is_admin:
        if st.button("📝 Hacer un test", use_container_width=True):
            cambiar_pagina("seleccionar_test")
            st.rerun()
        
        if st.button("📊 Ver mi progreso", use_container_width=True):
            cambiar_pagina("progreso")
            st.rerun()
        
        if st.button("📜 Historial de tests", use_container_width=True):
            cambiar_pagina("historial")
            st.rerun()
    
    # Mostrar botón admin solo para admin
    if is_admin:
        if st.button("🔧 Panel de administración", use_container_width=True):
            cambiar_pagina("admin")
            st.rerun()
    
    st.divider()
    
    if st.button("Cerrar sesión", use_container_width=True):
        cerrar_sesion()
        st.rerun()