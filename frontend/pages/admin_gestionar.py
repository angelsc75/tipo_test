"""Pestaña de gestión de preguntas."""

import streamlit as st
import requests
from config import API_URL


def pagina_gestionar_preguntas():
    """Gestión y edición de preguntas."""
    st.subheader("Gestionar Preguntas")
    
    # Filtros en fila
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        filtro_estado = st.selectbox(
            "Estado",
            ["pendiente", "aprobada", "rechazada", "todas"],
            key="filtro_estado"
        )
    
    with col2:
        # Selector de temario
        response_temarios = requests.get(f"{API_URL}/tests/temarios")
        temarios_opciones = {"Todos los temarios": None}
        temarios_data = {}
        if response_temarios.status_code == 200:
            for t in response_temarios.json():
                temarios_opciones[t['nombre'][:30]] = t['id']
                temarios_data[t['id']] = t
        
        filtro_temario = st.selectbox("Temario", list(temarios_opciones.keys()), key="filtro_temario")
        temario_id = temarios_opciones[filtro_temario]
    
    with col3:
        # Selector de bloque (solo si hay temario)
        bloques_opciones = {"Todos los bloques": None}
        bloque_id = None
        
        if temario_id:
            response_bloques = requests.get(f"{API_URL}/tests/temarios/{temario_id}/bloques")
            if response_bloques.status_code == 200:
                for b in response_bloques.json():
                    bloques_opciones[f"B{b['numero']}: {b['nombre'][:20]}"] = b['id']
        
        filtro_bloque = st.selectbox("Bloque", list(bloques_opciones.keys()), key="filtro_bloque")
        bloque_id = bloques_opciones[filtro_bloque]
    
    with col4:
        # Selector de tema (solo si hay bloque)
        temas_opciones = {"Todos los temas": None}
        tema_id = None
        
        if bloque_id:
            response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque_id}/temas")
            if response_temas.status_code == 200:
                for t in response_temas.json():
                    temas_opciones[f"T{t['numero']}: {t['titulo'][:20]}..."] = t['id']
        
        filtro_tema = st.selectbox("Tema", list(temas_opciones.keys()), key="filtro_tema")
        tema_id = temas_opciones[filtro_tema]
    
    # Construir params
    params = {}
    if filtro_estado != "todas":
        params["estado"] = filtro_estado
    if temario_id:
        params["temario_id"] = temario_id
    if tema_id:
        params["tema_id"] = tema_id
    
    # Si hay bloque pero no tema, filtrar por todos los temas del bloque
    if bloque_id and not tema_id:
        response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque_id}/temas")
        if response_temas.status_code == 200:
            temas_ids = [t['id'] for t in response_temas.json()]
            if temas_ids:
                params["tema_ids"] = ",".join(map(str, temas_ids))
    
    # Obtener preguntas
    response = requests.get(f"{API_URL}/admin/preguntas/filtrar", params=params)
    
    if response.status_code != 200:
        st.error("Error al cargar preguntas")
        return
    
    preguntas = response.json()
    
    # Filtrar por bloque si es necesario (filtro local)
    if bloque_id and not tema_id:
        response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque_id}/temas")
        if response_temas.status_code == 200:
            temas_ids = [t['id'] for t in response_temas.json()]
            preguntas = [p for p in preguntas if p.get('tema_id') in temas_ids]
    
    if not preguntas:
        st.info("No hay preguntas con estos filtros")
        return
    
    st.write(f"**{len(preguntas)} preguntas encontradas**")
    
    # Mostrar preguntas
    for p in preguntas[:30]:  # Limitar a 30 para rendimiento
        _mostrar_pregunta_editable(p)


def _mostrar_pregunta_editable(pregunta):
    """Muestra una pregunta con opciones de edición."""
    estado_emoji = {
        "pendiente": "⏳",
        "aprobada": "✅",
        "rechazada": "❌"
    }.get(pregunta.get('estado'), "❓")
    
    with st.expander(f"{estado_emoji} ID {pregunta['id']}: {pregunta['enunciado'][:60]}..."):
        pregunta_id = pregunta['id']
        
        # Enunciado editable
        nuevo_enunciado = st.text_area(
            "Enunciado",
            value=pregunta.get('enunciado', ''),
            key=f"enunciado_{pregunta_id}",
            height=100
        )
        
        # Opciones editables
        st.write("**Opciones:**")
        opciones = pregunta.get('opciones', [])
        nuevas_opciones = []
        
        for idx, op in enumerate(opciones):
            col1, col2 = st.columns([4, 1])
            with col1:
                nuevo_texto = st.text_input(
                    f"Opción {chr(97+idx)}",
                    value=op.get('texto', ''),
                    key=f"opcion_{pregunta_id}_{idx}"
                )
            with col2:
                es_correcta = st.checkbox(
                    "✓",
                    value=op.get('correcta', False),
                    key=f"correcta_{pregunta_id}_{idx}"
                )
            nuevas_opciones.append({"texto": nuevo_texto, "correcta": es_correcta})
        
        # Explicación
        explicacion = st.text_area(
            "Explicación",
            value=pregunta.get('explicacion', '') or '',
            key=f"explicacion_{pregunta_id}",
            height=80
        )
        
        # Validación de Anthropic
        validacion = pregunta.get('validacion_llm')
        if validacion:
            st.divider()
            st.write("**🤖 Validación de Anthropic:**")
            
            confianza = validacion.get('confianza', 0)
            es_valida = validacion.get('valida', False)
            
            if es_valida:
                st.success(f"✅ Válida (confianza: {confianza:.0%})")
            else:
                st.error(f"❌ Problemas detectados (confianza: {confianza:.0%})")
            
            problemas = validacion.get('problemas', [])
            if problemas:
                st.write("**Problemas:**")
                for prob in problemas:
                    st.write(f"- ⚠️ {prob}")
            
            sugerencias = validacion.get('sugerencias', [])
            if sugerencias:
                st.write("**Sugerencias:**")
                for sug in sugerencias:
                    st.write(f"- 💡 {sug}")
        
        st.divider()
        
        # Botones de acción
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("💾 Guardar", key=f"guardar_{pregunta_id}"):
                # Verificar que hay exactamente una correcta
                correctas = sum(1 for op in nuevas_opciones if op['correcta'])
                if correctas != 1:
                    st.error("Debe haber exactamente 1 opción correcta")
                else:
                    nuevo_contenido = {
                        "enunciado": nuevo_enunciado,
                        "opciones": nuevas_opciones,
                        "explicacion": explicacion
                    }
                    response = requests.put(
                        f"{API_URL}/admin/preguntas/{pregunta_id}",
                        json={"contenido": nuevo_contenido}
                    )
                    if response.status_code == 200:
                        st.success("Guardado")
                        st.rerun()
                    else:
                        st.error("Error al guardar")
        
        with col2:
            if pregunta.get('estado') != 'aprobada':
                if st.button("✅ Aprobar", key=f"aprobar_{pregunta_id}"):
                    response = requests.patch(f"{API_URL}/admin/preguntas/{pregunta_id}/aprobar")
                    if response.status_code == 200:
                        st.success("Aprobada")
                        st.rerun()
                    else:
                        st.error("Error")
        
        with col3:
            if pregunta.get('estado') != 'rechazada':
                if st.button("❌ Rechazar", key=f"rechazar_{pregunta_id}"):
                    response = requests.patch(f"{API_URL}/admin/preguntas/{pregunta_id}/rechazar")
                    if response.status_code == 200:
                        st.success("Rechazada")
                        st.rerun()
                    else:
                        st.error("Error")
        
        with col4:
            if st.button("🗑️ Eliminar", key=f"eliminar_{pregunta_id}"):
                response = requests.delete(f"{API_URL}/admin/preguntas/{pregunta_id}")
                if response.status_code == 200:
                    st.success("Eliminada")
                    st.rerun()
                else:
                    error = response.json().get('detail', 'Error')
                    st.error(error)