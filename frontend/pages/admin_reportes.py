"""Pestaña de reportes."""

import streamlit as st
import requests
from config import API_URL


def pagina_admin_reportes():
    """Gestión de reportes."""
    st.subheader("Reportes de usuarios")
    
    estado = st.selectbox("Filtrar por estado", ["pendiente", "resuelto"])
    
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
        _mostrar_reporte_con_pregunta(r)


def _mostrar_reporte_con_pregunta(reporte):
    """Muestra un reporte con la pregunta editable."""
    
    estado_emoji = "⏳" if reporte.get('estado') == 'pendiente' else "✅"
    
    with st.expander(f"{estado_emoji} Reporte #{reporte['id']} - Pregunta #{reporte['pregunta_id']}"):
        # Info del reporte
        st.write("### 📋 Datos del reporte")
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Usuario ID:** {reporte['usuario_id']}")
            st.write(f"**Fecha:** {reporte['created_at'][:10]}")
        with col2:
            st.write(f"**Estado:** {reporte['estado']}")
        
        st.write(f"**Comentario del usuario:**")
        st.info(reporte.get('comentario') or 'Sin comentario')
        
        st.divider()
        
        # Obtener pregunta completa
        pregunta_id = reporte['pregunta_id']
        response_pregunta = requests.get(f"{API_URL}/admin/pregunta/{pregunta_id}")
        
        pregunta = None
        if response_pregunta.status_code == 200:
            pregunta = response_pregunta.json()
        
        if not pregunta:
            st.error("No se pudo cargar la pregunta")
            if st.button("✅ Marcar resuelto", key=f"resolver_sin_pregunta_{reporte['id']}"):
                requests.patch(f"{API_URL}/admin/reportes/{reporte['id']}/resolver")
                st.rerun()
            return
        
        # Mostrar y editar pregunta
        st.write("### ✏️ Pregunta reportada")
        
        estado_pregunta_emoji = {
            "pendiente": "⏳",
            "aprobada": "✅",
            "rechazada": "❌"
        }.get(pregunta.get('estado'), "❓")
        st.write(f"**Estado de la pregunta:** {estado_pregunta_emoji} {pregunta.get('estado')}")
        
        # Enunciado editable
        nuevo_enunciado = st.text_area(
            "Enunciado",
            value=pregunta.get('enunciado', ''),
            key=f"rep_enunciado_{reporte['id']}",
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
                    key=f"rep_opcion_{reporte['id']}_{idx}"
                )
            with col2:
                es_correcta = st.checkbox(
                    "✓",
                    value=op.get('correcta', False),
                    key=f"rep_correcta_{reporte['id']}_{idx}"
                )
            nuevas_opciones.append({"texto": nuevo_texto, "correcta": es_correcta})
        
        # Explicación
        explicacion = st.text_area(
            "Explicación",
            value=pregunta.get('explicacion', '') or '',
            key=f"rep_explicacion_{reporte['id']}",
            height=80
        )
        
        # Validación de Anthropic si existe
        validacion = pregunta.get('validacion_llm')
        if validacion:
            st.divider()
            st.write("**🤖 Validación original de Anthropic:**")
            
            confianza = validacion.get('confianza', 0)
            es_valida = validacion.get('valida', False)
            
            if es_valida:
                st.success(f"✅ Válida (confianza: {confianza:.0%})")
            else:
                st.error(f"❌ Problemas detectados (confianza: {confianza:.0%})")
            
            problemas = validacion.get('problemas', [])
            if problemas:
                for prob in problemas:
                    st.write(f"- ⚠️ {prob}")
            
            sugerencias = validacion.get('sugerencias', [])
            if sugerencias:
                for sug in sugerencias:
                    st.write(f"- 💡 {sug}")
        
        st.divider()
        
        # Botones de acción para la pregunta
        st.write("**Acciones sobre la pregunta:**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Guardar cambios", key=f"rep_guardar_{reporte['id']}"):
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
                        st.success("Pregunta guardada")
                        st.rerun()
                    else:
                        st.error("Error al guardar")
        
        with col2:
            if pregunta.get('estado') != 'aprobada':
                if st.button("✅ Aprobar pregunta", key=f"rep_aprobar_{reporte['id']}"):
                    response = requests.patch(f"{API_URL}/admin/preguntas/{pregunta_id}/aprobar")
                    if response.status_code == 200:
                        st.success("Pregunta aprobada")
                        st.rerun()
                    else:
                        st.error("Error al aprobar")
        
        with col3:
            if pregunta.get('estado') != 'rechazada':
                if st.button("❌ Rechazar pregunta", key=f"rep_rechazar_{reporte['id']}"):
                    response = requests.patch(f"{API_URL}/admin/preguntas/{pregunta_id}/rechazar")
                    if response.status_code == 200:
                        st.success("Pregunta rechazada")
                        st.rerun()
                    else:
                        st.error("Error al rechazar")
        
        st.divider()
        
        # Botón para resolver reporte
        if reporte.get('estado') != 'resuelto':
            if st.button("✅ Marcar reporte como resuelto", key=f"rep_resolver_{reporte['id']}", use_container_width=True):
                requests.patch(f"{API_URL}/admin/reportes/{reporte['id']}/resolver")
                st.success("Reporte resuelto")
                st.rerun()