import streamlit as st
import requests
from datetime import datetime

# Configuración
API_URL = "http://localhost:8000"

# Configuración de la página
st.set_page_config(
    page_title="Tipo Test",
    page_icon="📝",
    layout="centered"
)

# Estado de sesión
if "usuario" not in st.session_state:
    st.session_state.usuario = None
if "pagina" not in st.session_state:
    st.session_state.pagina = "inicio"
if "sesion_test" not in st.session_state:
    st.session_state.sesion_test = None
if "preguntas" not in st.session_state:
    st.session_state.preguntas = []
if "pregunta_actual" not in st.session_state:
    st.session_state.pregunta_actual = 0
if "respuestas" not in st.session_state:
    st.session_state.respuestas = {}
if "tiempo_inicio" not in st.session_state:
    st.session_state.tiempo_inicio = None


def cambiar_pagina(pagina: str):
    st.session_state.pagina = pagina


def cerrar_sesion():
    st.session_state.usuario = None
    st.session_state.pagina = "inicio"
    st.session_state.sesion_test = None
    st.session_state.preguntas = []
    st.session_state.pregunta_actual = 0
    st.session_state.respuestas = {}


def resetear_test():
    st.session_state.sesion_test = None
    st.session_state.preguntas = []
    st.session_state.pregunta_actual = 0
    st.session_state.respuestas = {}
    st.session_state.tiempo_inicio = None


# --- Páginas ---

def pagina_inicio():
    st.title("📝 Tipo Test")
    st.write("Prepara tus oposiciones con tests personalizados")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Iniciar sesión", use_container_width=True):
            cambiar_pagina("login")
            st.rerun()
    
    with col2:
        if st.button("Registrarse", use_container_width=True):
            cambiar_pagina("registro")
            st.rerun()


def pagina_login():
    st.title("Iniciar sesión")
    
    email = st.text_input("Email")
    password = st.text_input("Contraseña", type="password")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Entrar", use_container_width=True):
            if email and password:
                response = requests.post(
                    f"{API_URL}/users/login",
                    json={"email": email, "password": password}
                )
                if response.status_code == 200:
                    st.session_state.usuario = response.json()
                    cambiar_pagina("menu")
                    st.rerun()
                else:
                    st.error("Email o contraseña incorrectos")
            else:
                st.warning("Completa todos los campos")
    
    with col2:
        if st.button("Volver", use_container_width=True):
            cambiar_pagina("inicio")
            st.rerun()


def pagina_registro():
    st.title("Registro")
    
    nombre = st.text_input("Nombre")
    email = st.text_input("Email")
    password = st.text_input("Contraseña", type="password")
    
    # Selector de temario
    response_temarios = requests.get(f"{API_URL}/tests/temarios")
    temarios_opciones = {}
    if response_temarios.status_code == 200:
        for t in response_temarios.json():
            temarios_opciones[t['nombre']] = t['id']
    
    if temarios_opciones:
        temario_seleccionado = st.selectbox(
            "¿Qué oposición preparas?",
            list(temarios_opciones.keys())
        )
        temario_id = temarios_opciones[temario_seleccionado]
    else:
        st.error("No hay temarios disponibles")
        temario_id = None
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Registrarse", use_container_width=True):
            if nombre and email and password and temario_id:
                response = requests.post(
                    f"{API_URL}/users/registro",
                    json={
                        "nombre": nombre,
                        "email": email,
                        "password": password,
                        "temario_id": temario_id
                    }
                )
                if response.status_code == 201:
                    st.success("Registro exitoso. Ya puedes iniciar sesión.")
                    cambiar_pagina("login")
                    st.rerun()
                else:
                    try:
                        error = response.json().get('detail', 'Error en el registro')
                    except:
                        error = "Error en el registro"
                    st.error(error)
            else:
                st.warning("Completa todos los campos")
    
    with col2:
        if st.button("Volver", use_container_width=True):
            cambiar_pagina("inicio")
            st.rerun()


def pagina_menu():
    st.title(f"Hola, {st.session_state.usuario['nombre']}")
    
    st.write("¿Qué quieres hacer?")
    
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
    if st.session_state.usuario.get('email') == 'admin@admin.com':
        st.divider()
        if st.button("🔧 Panel de administración", use_container_width=True):
            cambiar_pagina("admin")
            st.rerun()
    
    st.divider()
    
    if st.button("Cerrar sesión", use_container_width=True):
        cerrar_sesion()
        st.rerun()


# Reemplaza la función pagina_seleccionar_test en frontend/streamlit_app.py

def pagina_seleccionar_test():
    st.title("Seleccionar test")
    
    # Obtener temario del usuario
    temario_id = st.session_state.usuario.get('temario_id')
    temario_nombre = st.session_state.usuario.get('temario_nombre', 'Tu temario')
    
    st.info(f"📚 Temario: **{temario_nombre}**")
    
    if not temario_id:
        st.error("No tienes un temario asignado. Contacta con el administrador.")
        return
    
    # Tipo de test
    tipo_test = st.radio(
        "Tipo de test",
        ["Test de un tema", "Test de un bloque", "🎯 Simulacro de examen"],
        horizontal=True
    )
    
    if tipo_test == "🎯 Simulacro de examen":
        # Obtener configuración del examen
        response_config = requests.get(f"{API_URL}/tests/temarios/{temario_id}/config-examen")
        
        if response_config.status_code == 200:
            config = response_config.json().get('config_examen')
            if config:
                st.write(f"**Total preguntas:** {config.get('total_preguntas')}")
                st.write("**Distribución:**")
                for d in config.get('distribucion', []):
                    st.write(f"  - Bloque {d['bloque_num']}: {d['preguntas']} preguntas")
            else:
                st.warning("Este temario no tiene configuración de examen")
                return
        else:
            st.error("Error al obtener configuración del examen")
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Comenzar simulacro", use_container_width=True, type="primary"):
                response = requests.post(
                    f"{API_URL}/tests/iniciar",
                    params={"usuario_id": st.session_state.usuario['id']},
                    json={"temario_id": temario_id}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    st.session_state.sesion_test = data['sesion_id']
                    st.session_state.preguntas = data['preguntas']
                    st.session_state.pregunta_actual = 0
                    st.session_state.respuestas = {}
                    st.session_state.tiempo_inicio = datetime.now()
                    cambiar_pagina("hacer_test")
                    st.rerun()
                else:
                    try:
                        error_detail = response.json().get('detail', 'Error desconocido')
                    except:
                        error_detail = f"Error {response.status_code}"
                    st.error(f"Error al iniciar el test: {error_detail}")
        
        with col2:
            if st.button("Volver al menú", use_container_width=True):
                cambiar_pagina("menu")
                st.rerun()
        
        return
    
    # Obtener bloques del temario del usuario
    response_bloques = requests.get(f"{API_URL}/tests/temarios/{temario_id}/bloques")
    
    if response_bloques.status_code != 200:
        st.error("Error al cargar los bloques")
        return
    
    bloques = response_bloques.json()
    
    if not bloques:
        st.warning("Este temario no tiene bloques")
        return
    
    # Seleccionar bloque
    bloque_opciones = {f"Bloque {b['numero']}: {b['nombre']}": b['id'] for b in bloques}
    bloque_seleccionado = st.selectbox("Selecciona un bloque", list(bloque_opciones.keys()))
    bloque_id = bloque_opciones[bloque_seleccionado]
    
    tema_id = None
    if tipo_test == "Test de un tema":
        # Obtener temas del bloque
        response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque_id}/temas")
        
        if response_temas.status_code != 200:
            st.error("Error al cargar los temas")
            return
        
        temas = response_temas.json()
        
        if temas:
            tema_opciones = {f"Tema {t['numero']}: {t['titulo'][:50]}...": t['id'] for t in temas}
            tema_seleccionado = st.selectbox("Selecciona un tema", list(tema_opciones.keys()))
            tema_id = tema_opciones[tema_seleccionado]
        else:
            st.warning("Este bloque no tiene temas")
            return
    
    # Configuración
    st.subheader("Configuración")
    num_preguntas = st.slider("Número de preguntas", min_value=5, max_value=30, value=10)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Comenzar test", use_container_width=True, type="primary"):
            payload = {
                "config": {
                    "num_preguntas": num_preguntas,
                    "num_opciones": 4
                }
            }
            
            if tipo_test == "Test de un tema":
                payload["tema_id"] = tema_id
            else:
                payload["bloque_id"] = bloque_id
            
            response = requests.post(
                f"{API_URL}/tests/iniciar",
                params={"usuario_id": st.session_state.usuario['id']},
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                st.session_state.sesion_test = data['sesion_id']
                st.session_state.preguntas = data['preguntas']
                st.session_state.pregunta_actual = 0
                st.session_state.respuestas = {}
                st.session_state.tiempo_inicio = datetime.now()
                cambiar_pagina("hacer_test")
                st.rerun()
            else:
                try:
                    error_detail = response.json().get('detail', 'Error desconocido')
                except:
                    error_detail = f"Error {response.status_code}"
                st.error(f"Error al iniciar el test: {error_detail}")
    
    with col2:
        if st.button("Volver al menú", use_container_width=True):
            cambiar_pagina("menu")
            st.rerun()


def pagina_hacer_test():
    if not st.session_state.preguntas:
        st.error("No hay preguntas cargadas")
        cambiar_pagina("menu")
        st.rerun()
        return
    
    total_preguntas = len(st.session_state.preguntas)
    idx = st.session_state.pregunta_actual
    
    # Progreso
    st.progress((idx + 1) / total_preguntas)
    st.write(f"Pregunta {idx + 1} de {total_preguntas}")
    
    # Pregunta actual
    pregunta = st.session_state.preguntas[idx]
    
    st.subheader(pregunta['enunciado'])
    
    # Opciones
    opciones = pregunta['opciones']
    opciones_texto = [op['texto'] for op in opciones]
    
    # Recuperar respuesta previa si existe
    respuesta_previa = st.session_state.respuestas.get(pregunta['id'])
    index_previo = respuesta_previa if respuesta_previa is not None else None
    
    respuesta = st.radio(
        "Selecciona una respuesta:",
        range(len(opciones_texto)),
        format_func=lambda x: f"{chr(97+x)}) {opciones_texto[x]}",
        index=index_previo,
        key=f"pregunta_{pregunta['id']}"
    )
    
    # Guardar respuesta
    if respuesta is not None:
        st.session_state.respuestas[pregunta['id']] = respuesta
    
    # Navegación
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if idx > 0:
            if st.button("← Anterior", use_container_width=True):
                st.session_state.pregunta_actual -= 1
                st.rerun()
    
    with col2:
        # Mostrar cuántas respondidas
        respondidas = len(st.session_state.respuestas)
        st.write(f"Respondidas: {respondidas}/{total_preguntas}")
    
    with col3:
        if idx < total_preguntas - 1:
            if st.button("Siguiente →", use_container_width=True):
                st.session_state.pregunta_actual += 1
                st.rerun()
        else:
            if st.button("Finalizar ✓", use_container_width=True, type="primary"):
                if len(st.session_state.respuestas) < total_preguntas:
                    st.warning(f"Tienes {total_preguntas - len(st.session_state.respuestas)} preguntas sin responder")
                else:
                    cambiar_pagina("confirmar_finalizar")
                    st.rerun()
    
    # Botón para finalizar en cualquier momento
    st.divider()
    if st.button("Finalizar test ahora", use_container_width=True):
        cambiar_pagina("confirmar_finalizar")
        st.rerun()


def pagina_confirmar_finalizar():
    st.title("¿Finalizar test?")
    
    total = len(st.session_state.preguntas)
    respondidas = len(st.session_state.respuestas)
    
    if respondidas < total:
        st.warning(f"⚠️ Has respondido {respondidas} de {total} preguntas. Las no respondidas se contarán como incorrectas.")
    else:
        st.success(f"✓ Has respondido todas las preguntas ({total})")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Confirmar y ver resultados", use_container_width=True, type="primary"):
            # Enviar respuestas
            for pregunta_id, opcion in st.session_state.respuestas.items():
                tiempo = None
                if st.session_state.tiempo_inicio:
                    tiempo = (datetime.now() - st.session_state.tiempo_inicio).total_seconds() / len(st.session_state.preguntas)
                
                requests.post(
                    f"{API_URL}/tests/responder",
                    params={
                        "sesion_id": st.session_state.sesion_test,
                        "usuario_id": st.session_state.usuario['id']
                    },
                    json={
                        "pregunta_id": pregunta_id,
                        "opcion_elegida": opcion,
                        "tiempo_respuesta": tiempo
                    }
                )
            
            # Finalizar test
            response = requests.post(
                f"{API_URL}/tests/finalizar",
                params={"sesion_id": st.session_state.sesion_test}
            )
            
            if response.status_code == 200:
                st.session_state.resultado = response.json()
                cambiar_pagina("resultados")
                st.rerun()
            else:
                st.error("Error al finalizar el test")
    
    with col2:
        if st.button("Volver al test", use_container_width=True):
            cambiar_pagina("hacer_test")
            st.rerun()


def pagina_resultados():
    st.title("📊 Resultados")
    
    resultado = st.session_state.get('resultado', {})
    
    puntuacion = resultado.get('puntuacion', 0)
    correctas = resultado.get('correctas', 0)
    total = resultado.get('total_preguntas', 0)
    
    # Mostrar puntuación con color
    if puntuacion >= 70:
        st.success(f"## 🎉 ¡Muy bien! {puntuacion:.1f}%")
    elif puntuacion >= 50:
        st.warning(f"## 📈 Vas por buen camino: {puntuacion:.1f}%")
    else:
        st.error(f"## 💪 Sigue practicando: {puntuacion:.1f}%")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Correctas", correctas)
    
    with col2:
        st.metric("Incorrectas", total - correctas)
    
    with col3:
        st.metric("Total", total)
    
    # Mostrar revisión de preguntas
    st.divider()
    st.subheader("Revisión de preguntas")
    
    preguntas = st.session_state.get('preguntas', [])
    respuestas_usuario = st.session_state.get('respuestas', {})
    
    for i, pregunta in enumerate(preguntas, 1):
        pregunta_id = pregunta['id']
        opcion_usuario = respuestas_usuario.get(pregunta_id)
        
        # Obtener detalle completo de la pregunta
        response = requests.get(f"{API_URL}/admin/pregunta/{pregunta_id}")
        
        if response.status_code == 200:
            pregunta_completa = response.json()
            opciones = pregunta_completa.get('opciones', [])
            explicacion = pregunta_completa.get('explicacion', '')
            
            # Encontrar respuesta correcta
            respuesta_correcta_idx = None
            for idx, op in enumerate(opciones):
                if op.get('correcta'):
                    respuesta_correcta_idx = idx
                    break
            
            es_correcta = opcion_usuario == respuesta_correcta_idx
            
            # Mostrar pregunta
            with st.expander(
                f"{'✅' if es_correcta else '❌'} Pregunta {i}: {pregunta['enunciado'][:60]}...",
                expanded=not es_correcta
            ):
                st.write(f"**{pregunta['enunciado']}**")
                st.write("")
                
                for idx, op in enumerate(opciones):
                    letra = chr(97 + idx)
                    texto = op.get('texto', '')
                    
                    if idx == respuesta_correcta_idx and idx == opcion_usuario:
                        st.write(f"✅ {letra}) {texto} ← Tu respuesta (correcta)")
                    elif idx == respuesta_correcta_idx:
                        st.write(f"✅ {letra}) {texto} ← Respuesta correcta")
                    elif idx == opcion_usuario:
                        st.write(f"❌ {letra}) {texto} ← Tu respuesta")
                    else:
                        st.write(f"⚪ {letra}) {texto}")
                
                if not es_correcta and explicacion:
                    st.info(f"**Explicación:** {explicacion}")
                
                # Botón para reportar error
                st.write("")
                with st.popover("🚩 Reportar error"):
                    comentario = st.text_area(
                        "¿Qué error has detectado?",
                        key=f"comentario_{pregunta_id}",
                        placeholder="Ej: La respuesta correcta está mal, el artículo citado no es correcto..."
                    )
                    if st.button("Enviar reporte", key=f"reportar_{pregunta_id}"):
                        response = requests.post(
                            f"{API_URL}/tests/reportar",
                            params={
                                "pregunta_id": pregunta_id,
                                "usuario_id": st.session_state.usuario['id'],
                                "comentario": comentario if comentario else None
                            }
                        )
                        if response.status_code == 200:
                            st.success("Reporte enviado. ¡Gracias!")
                        else:
                            st.error("Error al enviar el reporte")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Hacer otro test", use_container_width=True, type="primary"):
            resetear_test()
            cambiar_pagina("seleccionar_test")
            st.rerun()
    
    with col2:
        if st.button("Volver al menú", use_container_width=True):
            resetear_test()
            cambiar_pagina("menu")
            st.rerun()


def pagina_progreso():
    st.title("📊 Mi progreso")
    
    usuario_id = st.session_state.usuario['id']
    temario_id = st.session_state.usuario.get('temario_id')
    temario_nombre = st.session_state.usuario.get('temario_nombre', 'Tu temario')
    
    # Estadísticas generales
    response = requests.get(f"{API_URL}/users/{usuario_id}/estadisticas")
    
    if response.status_code == 200:
        stats = response.json()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Tests completados", stats.get('total_tests', 0))
        
        with col2:
            st.metric("Preguntas respondidas", stats.get('total_respuestas', 0))
        
        with col3:
            st.metric("% Acierto global", f"{stats.get('porcentaje_acierto', 0)}%")
    
    st.divider()
    
    if not temario_id:
        st.warning("No tienes un temario asignado")
        return
    
    # Tabs para diferentes vistas
    tab1, tab2, tab3, tab4 = st.tabs(["📚 Por tema", "📦 Por bloque", "🎯 Temario", "📈 Evolución"])
    
    # Obtener datos comunes
    response_bloques = requests.get(f"{API_URL}/tests/temarios/{temario_id}/bloques")
    if response_bloques.status_code != 200:
        st.error("Error al cargar bloques")
        return
    bloques = response_bloques.json()
    
    response_stats = requests.get(f"{API_URL}/tests/estadisticas/{usuario_id}")
    stats_por_tema = {}
    if response_stats.status_code == 200:
        for stat in response_stats.json():
            stats_por_tema[stat['tema_id']] = stat
    
    # TAB 1: Por tema
    with tab1:
        st.subheader("Rendimiento por tema")
        
        for bloque in sorted(bloques, key=lambda b: b['numero']):
            st.write(f"### Bloque {bloque['numero']}: {bloque['nombre']}")
            
            response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque['id']}/temas")
            if response_temas.status_code != 200:
                continue
            
            temas = response_temas.json()
            
            for tema in sorted(temas, key=lambda t: t['numero']):
                stat = stats_por_tema.get(tema['id'])
                
                if stat and stat.get('total_respuestas', 0) > 0:
                    porcentaje = stat.get('porcentaje', 0)
                    total = stat.get('total_respuestas', 0)
                    correctas = stat.get('correctas', 0)
                    
                    if porcentaje >= 70:
                        icono = "✅"
                    elif porcentaje >= 50:
                        icono = "📈"
                    else:
                        icono = "📚"
                    
                    st.write(f"{icono} **Tema {tema['numero']}:** {tema['titulo'][:50]}... ({correctas}/{total} - {porcentaje:.0f}%)")
                else:
                    st.write(f"⚪ **Tema {tema['numero']}:** {tema['titulo'][:50]}... (Sin datos)")
    
    # TAB 2: Por bloque
    with tab2:
        st.subheader("Rendimiento por bloque")
        
        for bloque in sorted(bloques, key=lambda b: b['numero']):
            response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque['id']}/temas")
            if response_temas.status_code != 200:
                continue
            
            temas = response_temas.json()
            
            # Agregar estadísticas del bloque
            total_bloque = 0
            correctas_bloque = 0
            
            for tema in temas:
                stat = stats_por_tema.get(tema['id'])
                if stat:
                    total_bloque += stat.get('total_respuestas', 0)
                    correctas_bloque += stat.get('correctas', 0)
            
            if total_bloque > 0:
                porcentaje_bloque = (correctas_bloque / total_bloque) * 100
                
                if porcentaje_bloque >= 70:
                    icono = "✅"
                elif porcentaje_bloque >= 50:
                    icono = "📈"
                else:
                    icono = "📚"
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"{icono} **Bloque {bloque['numero']}:** {bloque['nombre']}")
                with col2:
                    st.write(f"{correctas_bloque}/{total_bloque} ({porcentaje_bloque:.0f}%)")
                
                # Barra de progreso
                st.progress(porcentaje_bloque / 100)
            else:
                st.write(f"⚪ **Bloque {bloque['numero']}:** {bloque['nombre']} (Sin datos)")
            
            st.write("")
    
    # TAB 3: Temario completo
    with tab3:
        st.subheader(f"Resumen: {temario_nombre}")
        
        # Agregar todo
        total_temario = 0
        correctas_temario = 0
        temas_con_datos = 0
        temas_total = 0
        
        for bloque in bloques:
            response_temas = requests.get(f"{API_URL}/tests/bloques/{bloque['id']}/temas")
            if response_temas.status_code != 200:
                continue
            
            temas = response_temas.json()
            temas_total += len(temas)
            
            for tema in temas:
                stat = stats_por_tema.get(tema['id'])
                if stat and stat.get('total_respuestas', 0) > 0:
                    total_temario += stat.get('total_respuestas', 0)
                    correctas_temario += stat.get('correctas', 0)
                    temas_con_datos += 1
        
        if total_temario > 0:
            porcentaje_temario = (correctas_temario / total_temario) * 100
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Respuestas correctas", f"{correctas_temario}/{total_temario}")
            
            with col2:
                st.metric("% Acierto", f"{porcentaje_temario:.1f}%")
            
            with col3:
                st.metric("Temas practicados", f"{temas_con_datos}/{temas_total}")
            
            st.write("")
            st.write("**Progreso global:**")
            st.progress(porcentaje_temario / 100)
            
            # Mensaje motivacional
            if porcentaje_temario >= 70:
                st.success("🎉 ¡Excelente progreso! Sigue así.")
            elif porcentaje_temario >= 50:
                st.info("📈 Vas por buen camino. ¡A por el 70%!")
            else:
                st.warning("💪 Sigue practicando. ¡Tú puedes!")
        else:
            st.info("Aún no has respondido preguntas. ¡Empieza un test!")
    
    # TAB 4: Evolución temporal
    with tab4:
        st.subheader("Evolución temporal")
        
        response_evolucion = requests.get(f"{API_URL}/tests/estadisticas/{usuario_id}/evolucion")
        
        if response_evolucion.status_code == 200:
            datos = response_evolucion.json()
            
            if datos and len(datos) > 0:
                import pandas as pd
                
                df = pd.DataFrame(datos)
                df['fecha'] = pd.to_datetime(df['fecha'])
                df = df.sort_values('fecha')
                
                # Gráfica de % acierto
                st.write("**% de acierto por día**")
                st.line_chart(df.set_index('fecha')['porcentaje'])
                
                # Gráfica de preguntas respondidas
                st.write("**Preguntas respondidas por día**")
                st.bar_chart(df.set_index('fecha')['total_respuestas'])
            else:
                st.info("No hay datos suficientes para mostrar la evolución.")
        else:
            st.info("No hay datos de evolución disponibles.")
    
    st.divider()
    
    if st.button("Volver al menú", use_container_width=True):
        cambiar_pagina("menu")
        st.rerun()


def pagina_historial():
    st.title("📜 Historial de tests")
    
    usuario_id = st.session_state.usuario['id']
    
    response = requests.get(
        f"{API_URL}/tests/historial/{usuario_id}",
        params={"limite": 20}
    )
    
    if response.status_code == 200:
        historial = response.json()
        
        if historial:
            for test in historial:
                fecha = test.get('fecha', '')[:10]
                nombre = test.get('nombre', 'Test')
                puntuacion = test.get('puntuacion', 0)
                
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    st.write(f"📅 {fecha}")
                
                with col2:
                    st.write(nombre[:40])
                
                with col3:
                    if puntuacion >= 70:
                        st.write(f"✅ {puntuacion:.0f}%")
                    elif puntuacion >= 50:
                        st.write(f"📈 {puntuacion:.0f}%")
                    else:
                        st.write(f"📚 {puntuacion:.0f}%")
                
                st.divider()
        else:
            st.info("Aún no has realizado ningún test")
    else:
        st.error("Error al cargar el historial")
    
    if st.button("Volver al menú", use_container_width=True):
        cambiar_pagina("menu")
        st.rerun()


# --- Router de páginas ---

def main():
    paginas = {
        "inicio": pagina_inicio,
        "login": pagina_login,
        "registro": pagina_registro,
        "menu": pagina_menu,
        "seleccionar_test": pagina_seleccionar_test,
        "hacer_test": pagina_hacer_test,
        "confirmar_finalizar": pagina_confirmar_finalizar,
        "resultados": pagina_resultados,
        "progreso": pagina_progreso,
        "historial": pagina_historial,
        "admin": pagina_admin
    }
    
    pagina_actual = st.session_state.pagina
    
    if pagina_actual in paginas:
        paginas[pagina_actual]()
    else:
        pagina_inicio()
def pagina_admin():
    st.title("🔧 Panel de Administración")
    
    # Verificar si es admin (por ahora, simple)
    if st.session_state.usuario.get('email') != 'admin@admin.com':
        st.warning("Acceso solo para administradores")
        if st.button("Volver al menú"):
            cambiar_pagina("menu")
            st.rerun()
        return
    
    tab1, tab2, tab3 = st.tabs(["📝 Preguntas pendientes", "🚩 Reportes", "📊 Estadísticas"])
    
    with tab1:
        pagina_admin_preguntas()
    
    with tab2:
        pagina_admin_reportes()
    
    with tab3:
        pagina_admin_estadisticas()
    
    st.divider()
    if st.button("Volver al menú"):
        cambiar_pagina("menu")
        st.rerun()


def pagina_admin_preguntas():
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
    
    # Obtener preguntas según filtro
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


def pagina_admin_reportes():
    st.subheader("Reportes de usuarios")
    
    # Selector de estado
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
            
            st.write("")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("✅ Marcar resuelto", key=f"resolver_{r['id']}", use_container_width=True):
                    resp = requests.patch(f"{API_URL}/admin/reportes/{r['id']}/resolver")
                    if resp.status_code == 200:
                        st.success("Reporte resuelto")
                        st.rerun()
                    else:
                        st.error("Error")
            
            with col2:
                if st.button("🔗 Ver pregunta", key=f"ver_{r['id']}", use_container_width=True):
                    st.session_state.ver_pregunta_id = r['pregunta_id']
                    st.rerun()


def pagina_admin_estadisticas():
    st.subheader("Estadísticas generales")
    
    # Contar preguntas por estado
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
        st.metric("Temas", "9")  # Por ahora fijo


if __name__ == "__main__":
    main()