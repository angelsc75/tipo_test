"""Página de inicio."""

import streamlit as st
from utils.session import cambiar_pagina


def pagina_inicio():
    st.title("🎯 Tipo Test")
    st.write("Prepara tus oposiciones con tests personalizados")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Iniciar sesión", use_container_width=True):
            cambiar_pagina("login")
            st.rerun()
    
    with col2:
        if st.button("Registrarse", use_container_width=True):
            # metodo comentado para controlar usuarios en despliegue
            # cambiar_pagina("registro")
            st.rerun()