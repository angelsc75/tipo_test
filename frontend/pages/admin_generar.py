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
    if response_tema.status_code != 200:
        st.error("Error al cargar info del tema")
        return
    
    tema_info = response_tema.json()
    st.info(f"**Título completo:** {tema_info.get('titulo', '')}")
    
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
    
    # Verificar si ya tiene conceptos
    conceptos_existentes = tema_info.get('conceptos_clave', [])
    
    if conceptos_existentes:
        # Ya tiene conceptos - mostrarlos y permitir generar preguntas directamente
        st.write("### ✅ Conceptos clave del tema")
        st.success(f"Este tema ya tiene {len(conceptos_existentes)} conceptos generados")
        
        for i, c in enumerate(conceptos_existentes, 1):
            st.write(f"{i}. {c}")
        
        # Opción para regenerar conceptos si lo desea
        with st.expander("🔄 ¿Regenerar conceptos?"):
            st.warning("Solo regenera si los conceptos actuales no son adecuados")
            if st.button("🔍 Regenerar conceptos", key="btn_regenerar_conceptos"):
                with st.spinner("Regenerando conceptos con IA..."):
                    response = requests.post(f"{API_URL}/admin/temas/{tema_id}/conceptos")
                    
                    if response.status_code == 200:
                        st.success("Conceptos regenerados correctamente")
                        st.rerun()
                    else:
                        st.error(f"Error: {response.json().get('detail', 'Error desconocido')}")
        
        st.divider()
        
        # Generar preguntas directamente
        st.write("### 📝 Generar Preguntas")
        
        num_preguntas = st.slider("Número de preguntas a generar", 5, 25, 10, key="num_preguntas_con_conceptos")
        
        if st.button("✨ Generar preguntas", key="btn_generar_con_conceptos"):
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
                    
                    st.info("Ve a la pestaña 'Gestionar Preguntas' para revisar las pendientes")
                else:
                    st.error(f"Error: {response.json().get('detail', 'Error desconocido')}")
    
    else:
        # No tiene conceptos - flujo con paso 1 y paso 2
        st.write("### Paso 1: Generar Conceptos")
        st.warning("Este tema aún no tiene conceptos. Genera los conceptos primero.")
        
        if st.button("🔍 Analizar tema y generar conceptos", key="btn_conceptos"):
            with st.spinner("Analizando tema con IA..."):
                response = requests.post(f"{API_URL}/admin/temas/{tema_id}/conceptos")
                
                if response.status_code == 200:
                    st.success("Conceptos generados correctamente")
                    st.rerun()
                else:
                    st.error(f"Error: {response.json().get('detail', 'Error desconocido')}")