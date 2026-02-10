"""Página de historial de tests."""

import streamlit as st
import requests
from config import API_URL
from utils.session import cambiar_pagina


def pagina_historial():
    st.title("📜 Historial de tests")
    
    usuario_id = st.session_state.usuario['id']
    
    response = requests.get(f"{API_URL}/tests/historial/{usuario_id}", params={"limite": 20})
    
    if response.status_code != 200:
        st.error("Error al cargar el historial")
        return
    
    historial = response.json()
    
    if not historial:
        st.info("Aún no has completado ningún test")
    else:
        for test in historial:
            puntuacion = test.get('puntuacion', 0)
            
            if puntuacion >= 70:
                icono = "✅"
            elif puntuacion >= 50:
                icono = "📈"
            else:
                icono = "📚"
            
            fecha = test.get('created_at', '')[:10]
            nombre = test.get('nombre', 'Test')
            
            st.write(f"{icono} **{fecha}** - {nombre}: {puntuacion:.0f}%")
    
    st.divider()
    
    if st.button("Volver al menú", use_container_width=True):
        cambiar_pagina("menu")
        st.rerun()