"""Pestaña de configuración de exámenes."""

import streamlit as st
import requests
from config import API_URL


def pagina_config_examen():
    """Configuración de simulacros de examen."""
    st.subheader("Configurar Simulacro de Examen")
    
    # Selector de temario
    response_temarios = requests.get(f"{API_URL}/tests/temarios")
    if response_temarios.status_code != 200:
        st.error("Error al cargar temarios")
        return
    
    temarios = response_temarios.json()
    temario_opciones = {t['nombre']: t['id'] for t in temarios}
    
    temario_seleccionado = st.selectbox(
        "Selecciona el temario",
        list(temario_opciones.keys()),
        key="config_temario"
    )
    temario_id = temario_opciones[temario_seleccionado]
    
    # Obtener configuración actual
    response_config = requests.get(f"{API_URL}/tests/temarios/{temario_id}/config-examen")
    config_actual = None
    if response_config.status_code == 200:
        config_actual = response_config.json().get('config_examen')
    
    # Obtener bloques del temario
    response_bloques = requests.get(f"{API_URL}/tests/temarios/{temario_id}/bloques")
    if response_bloques.status_code != 200:
        st.error("Error al cargar bloques")
        return
    
    bloques = response_bloques.json()
    
    if not bloques:
        st.warning("Este temario no tiene bloques")
        return
    
    st.divider()
    
    # Mostrar configuración actual
    if config_actual:
        st.success("✅ Este temario tiene configuración de examen")
        st.write(f"**Total preguntas:** {config_actual.get('total_preguntas')}")
        st.write("**Distribución actual:**")
        for d in config_actual.get('distribucion', []):
            st.write(f"  - Bloque {d['bloque_num']}: {d['preguntas']} preguntas")
        st.divider()
    else:
        st.warning("⚠️ Este temario no tiene configuración de examen")
    
    # Formulario de configuración
    st.write("### Nueva configuración")
    
    distribucion = []
    total_preguntas = 0
    
    for bloque in bloques:
        # Obtener valor actual si existe
        valor_actual = 0
        if config_actual:
            for d in config_actual.get('distribucion', []):
                if d['bloque_num'] == bloque['numero']:
                    valor_actual = d['preguntas']
                    break
        
        num_preguntas = st.number_input(
            f"Bloque {bloque['numero']}: {bloque['nombre']}",
            min_value=0,
            max_value=100,
            value=valor_actual,
            key=f"bloque_{bloque['id']}"
        )
        
        if num_preguntas > 0:
            distribucion.append({
                "bloque_num": bloque['numero'],
                "preguntas": num_preguntas
            })
            total_preguntas += num_preguntas
    
    st.write(f"**Total preguntas:** {total_preguntas}")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("💾 Guardar configuración", use_container_width=True):
            if total_preguntas == 0:
                st.error("Debes asignar al menos 1 pregunta")
                return
            
            config = {
                "total_preguntas": total_preguntas,
                "distribucion": distribucion
            }
            
            response = requests.put(
                f"{API_URL}/admin/temarios/{temario_id}/config-examen",
                json=config
            )
            
            if response.status_code == 200:
                st.success("✅ Configuración guardada")
                st.rerun()
            else:
                st.error(f"Error: {response.json().get('detail', 'Error desconocido')}")
    
    with col2:
        if st.button("🗑️ Eliminar configuración", use_container_width=True):
            response = requests.put(
                f"{API_URL}/admin/temarios/{temario_id}/config-examen",
                json=None
            )
            
            if response.status_code == 200:
                st.success("Configuración eliminada")
                st.rerun()
            else:
                st.error("Error al eliminar")