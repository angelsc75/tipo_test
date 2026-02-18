"""Pestaña de generación de preguntas."""

import streamlit as st
import requests
from config import API_URL


def pagina_generar_preguntas():
    """Generación de preguntas con LLM."""
    st.subheader("Generar Preguntas")
    
    # Selector de temario
    response_temarios = requests.get(f"{API_URL}/tests/temarios")
    if response_temarios.status_code != 200:
        st.error("Error al cargar temarios")
        return
    
    temarios = response_temarios.json()
    temario_opciones = {t['nombre']: t['id'] for t in temarios}
    
    temario_seleccionado = st.selectbox(
        "Temario",
        list(temario_opciones.keys()),
        key="gen_temario"
    )
    temario_id = temario_opciones[temario_seleccionado]
    
    # Selector de bloque
    response_bloques = requests.get(f"{API_URL}/tests/temarios/{temario_id}/bloques")
    if response_bloques.status_code != 200:
        st.error("Error al cargar bloques")
        return
    
    bloques = response_bloques.json()
    bloque_opciones = {f"Bloque {b['numero']}: {b['nombre']}": b['id'] for b in bloques}
    
    bloque_seleccionado = st.selectbox(
        "Bloque",
        list(bloque_opciones.keys()),
        key="gen_bloque"
    )
    bloque_id = bloque_opciones[bloque_seleccionado]
    
    # Selector de tema
    response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque_id}/temas")
    if response_temas.status_code != 200:
        st.error("Error al cargar temas")
        return
    
    temas = response_temas.json()
    if not temas:
        st.warning("Este bloque no tiene temas")
        return
    
    tema_opciones = {f"Tema {t['numero']}: {t['titulo'][:50]}...": t['id'] for t in temas}
    
    tema_seleccionado = st.selectbox(
        "Tema",
        list(tema_opciones.keys()),
        key="gen_tema"
    )
    tema_id = tema_opciones[tema_seleccionado]
    
    # Obtener info del tema
    response_tema = requests.get(f"{API_URL}/admin/temas/{tema_id}")
    if response_tema.status_code == 200:
        tema_info = response_tema.json()
        st.info(f"**Título completo:** {tema_info.get('titulo', '')}")
        
        # Mostrar conceptos existentes
        conceptos = tema_info.get('conceptos_clave', [])
        if conceptos:
            st.write("**Conceptos clave actuales:**")
            st.write(", ".join(conceptos))
        
        # Estadísticas
        stats = tema_info.get('estadisticas', {})
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Preguntas", stats.get('num_preguntas', 0))
        with col2:
            st.metric("Activas", stats.get('num_preguntas_activas', 0))
        with col3:
            st.metric("Pendientes", stats.get('num_preguntas_pendientes', 0))
    
    st.divider()
    
    # Paso 1: Generar conceptos
    st.write("### Paso 1: Generar Conceptos")
    
    if st.button("🔍 Analizar tema y generar conceptos", key="btn_conceptos"):
        with st.spinner("Analizando tema con IA..."):
            response = requests.post(f"{API_URL}/admin/temas/{tema_id}/conceptos")
            
            if response.status_code == 200:
                data = response.json()
                st.session_state['conceptos_generados'] = data
                st.success("Conceptos generados correctamente")
            else:
                st.error(f"Error: {response.json().get('detail', 'Error desconocido')}")
    
    # Mostrar conceptos generados
    if 'conceptos_generados' in st.session_state:
        data = st.session_state['conceptos_generados']
        
        st.write("**Análisis del tema:**")
        analisis = data.get('analisis', {})
        st.write(f"- Epígrafes detectados: {analisis.get('num_epigrafes', 0)}")
        
        epigrafes = analisis.get('epigrafes', [])
        if epigrafes:
            for ep in epigrafes:
                st.write(f"  - {ep}")
        
        st.write(f"**Total conceptos:** {data.get('total_conceptos', 0)}")
        
        conceptos = data.get('conceptos', [])
        if conceptos:
            st.write("**Conceptos generados:**")
            for i, c in enumerate(conceptos, 1):
                st.write(f"{i}. {c}")
    
    st.divider()
    
    # Paso 2: Generar preguntas
    st.write("### Paso 2: Generar Preguntas")
    
    num_preguntas = st.slider("Número de preguntas a generar", 5, 20, 10, key="num_preguntas")
    
    if st.button("✨ Generar preguntas", key="btn_generar"):
        if 'conceptos_generados' not in st.session_state:
            st.warning("Primero genera los conceptos (Paso 1)")
            return
        
        with st.spinner(f"Generando {num_preguntas} preguntas... (esto puede tardar 1-2 minutos)"):
            response = requests.post(
                f"{API_URL}/admin/temas/{tema_id}/preguntas",
                params={"num_preguntas": num_preguntas}
            )
            
            if response.status_code == 200:
                data = response.json()
                st.success(f"✅ {data.get('mensaje', 'Preguntas generadas')}")
                
                resumen = data.get('resumen', {})
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Generadas", resumen.get('total_generadas', 0))
                with col2:
                    st.metric("Aprobadas auto", resumen.get('aprobadas_auto', 0))
                with col3:
                    st.metric("Pendientes revisión", resumen.get('pendientes_revision', 0))
                
                # Limpiar conceptos para próxima generación
                if 'conceptos_generados' in st.session_state:
                    del st.session_state['conceptos_generados']
                
                st.info("Ve a la pestaña 'Gestionar Preguntas' para revisar las pendientes")
            else:
                st.error(f"Error: {response.json().get('detail', 'Error desconocido')}")