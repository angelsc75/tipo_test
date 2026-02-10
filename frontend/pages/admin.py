"""Página de administración."""

import streamlit as st
import requests
from config import API_URL
from utils.session import cambiar_pagina


def pagina_admin():
    st.title("🔧 Panel de Administración")
    
    # Verificar si es admin
    if st.session_state.usuario.get('email') != 'admin@admin.com':
        st.warning("Acceso solo para administradores")
        if st.button("Volver al menú"):
            cambiar_pagina("menu")
            st.rerun()
        return
    
    tab1, tab2, tab3 = st.tabs(["📝 Preguntas", "🚩 Reportes", "📊 Estadísticas"])
    
    with tab1:
        _pagina_admin_preguntas()
    
    with tab2:
        _pagina_admin_reportes()
    
    with tab3:
        _pagina_admin_estadisticas()
    
    st.divider()
    if st.button("Volver al menú"):
        cambiar_pagina("menu")
        st.rerun()


def _pagina_admin_preguntas():
    """Gestión de preguntas."""
    st.subheader("Gestión de preguntas")
    
    # Filtros en columnas
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        filtro_estado = st.selectbox(
            "Estado:",
            ["Todas", "Pendientes", "Aprobadas", "Rechazadas"]
        )
    
    with col2:
        # Obtener temarios
        response_temarios = requests.get(f"{API_URL}/tests/temarios")
        temarios_opciones = {"Todos los temarios": None}
        if response_temarios.status_code == 200:
            for t in response_temarios.json():
                temarios_opciones[t['nombre'][:30] + "..."] = t['id']
        
        filtro_temario = st.selectbox("Temario:", list(temarios_opciones.keys()))
        temario_id = temarios_opciones[filtro_temario]
    
    with col3:
        # Obtener bloques del temario seleccionado
        bloques_opciones = {"Todos los bloques": None}
        if temario_id:
            response_bloques = requests.get(f"{API_URL}/tests/temarios/{temario_id}/bloques")
            if response_bloques.status_code == 200:
                for b in response_bloques.json():
                    bloques_opciones[f"Bloque {b['numero']}: {b['nombre'][:20]}..."] = b['id']
        
        filtro_bloque = st.selectbox("Bloque:", list(bloques_opciones.keys()))
        bloque_id = bloques_opciones[filtro_bloque]
    
    with col4:
        # Obtener temas del bloque seleccionado
        temas_opciones = {"Todos los temas": None}
        if bloque_id:
            response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque_id}/temas")
            if response_temas.status_code == 200:
                for t in response_temas.json():
                    temas_opciones[f"Tema {t['numero']}: {t['titulo'][:25]}..."] = t['id']
        
        filtro_tema = st.selectbox("Tema:", list(temas_opciones.keys()))
        tema_id = temas_opciones[filtro_tema]
    
    # Búsqueda
    busqueda = st.text_input("🔍 Buscar en enunciado:", placeholder="Escribe para buscar...")
    
    # Construir parámetros
    params = {}
    if temario_id:
        params["temario_id"] = temario_id
    if tema_id:
        params["tema_id"] = tema_id
    if busqueda:
        params["busqueda"] = busqueda
    
    if filtro_estado == "Pendientes":
        params["estado"] = "pendiente"
    elif filtro_estado == "Aprobadas":
        params["estado"] = "aprobada"
    elif filtro_estado == "Rechazadas":
        params["estado"] = "rechazada"
    
    response = requests.get(f"{API_URL}/admin/preguntas/filtrar", params=params)
    
    if response.status_code != 200:
        st.error("Error al cargar preguntas")
        return
    
    preguntas = response.json()
    
    if not preguntas:
        st.info("No hay preguntas con estos filtros")
        return
    
    # Paginación
    total = len(preguntas)
    por_pagina = 10
    total_paginas = (total + por_pagina - 1) // por_pagina
    
    st.write(f"**{total} preguntas encontradas**")
    
    pagina = st.number_input(
        f"Página (1-{total_paginas}):",
        min_value=1,
        max_value=max(1, total_paginas),
        value=1
    )
    
    inicio = (pagina - 1) * por_pagina
    fin = inicio + por_pagina
    preguntas_pagina = preguntas[inicio:fin]
    
    st.write(f"Mostrando {inicio + 1}-{min(fin, total)} de {total}")
    
    # Mostrar preguntas
    for p in preguntas_pagina:
        estado_emoji = {
            "pendiente": "⏳",
            "aprobada": "✅",
            "rechazada": "❌"
        }.get(p.get('estado'), "❓")
        
        with st.expander(f"{estado_emoji} ID {p['id']}: {p['enunciado'][:60]}..."):
            st.write(f"**Enunciado:** {p['enunciado']}")
            st.write(f"**Estado:** {p.get('estado', 'desconocido')}")
            st.write("")
            st.write("**Opciones:**")
            for idx, op in enumerate(p.get('opciones', [])):
                letra = chr(97 + idx)
                marca = "✅" if op.get('correcta') else "⚪"
                st.write(f"{marca} {letra}) {op.get('texto', '')}")
            
            if p.get('explicacion'):
                st.info(f"**Explicación:** {p['explicacion']}")
            
            # Validación LLM
            if p.get('validacion_llm'):
                val = p['validacion_llm']
                st.write("---")
                st.write("**Validación LLM:**")
                if val.get('valida'):
                    st.success(f"✅ Válida (confianza: {val.get('confianza', 0)})")
                else:
                    st.error(f"❌ Problemas (confianza: {val.get('confianza', 0)})")
                    for prob in val.get('problemas', []):
                        st.write(f"- {prob}")
            
            # Botones
            col1, col2 = st.columns(2)
            
            with col1:
                if p.get('estado') != 'aprobada':
                    if st.button("✅ Aprobar", key=f"aprobar_{p['id']}"):
                        requests.patch(f"{API_URL}/admin/preguntas/{p['id']}/aprobar")
                        st.rerun()
            
            with col2:
                if p.get('estado') != 'rechazada':
                    if st.button("❌ Rechazar", key=f"rechazar_{p['id']}"):
                        requests.patch(f"{API_URL}/admin/preguntas/{p['id']}/rechazar")
                        st.rerun()


def _pagina_admin_reportes():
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


def _pagina_admin_estadisticas():
    """Estadísticas generales."""
    st.subheader("Estadísticas generales")
    
    response_pendientes = requests.get(f"{API_URL}/admin/preguntas/pendientes")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if response_pendientes.status_code == 200:
            pendientes = len(response_pendientes.json())
            st.metric("Pendientes", pendientes)
        else:
            st.metric("Pendientes", "?")
    
    with col2:
        response_reportes = requests.get(f"{API_URL}/admin/reportes", params={"estado": "pendiente"})
        if response_reportes.status_code == 200:
            reportes = len(response_reportes.json())
            st.metric("Reportes pendientes", reportes)
        else:
            st.metric("Reportes pendientes", "?")
    
    with col3:
        response_temarios = requests.get(f"{API_URL}/tests/temarios")
        if response_temarios.status_code == 200:
            temarios = len(response_temarios.json())
            st.metric("Temarios", temarios)
        else:
            st.metric("Temarios", "?")