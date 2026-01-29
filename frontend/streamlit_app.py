import streamlit as st
import requests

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


def cambiar_pagina(pagina: str):
    st.session_state.pagina = pagina


def cerrar_sesion():
    st.session_state.usuario = None
    st.session_state.pagina = "inicio"


# --- Páginas ---

def pagina_inicio():
    st.title("📝 Tipo Test")
    st.write("Prepara tus oposiciones con tests personalizados")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Iniciar sesión", use_container_width=True):
            cambiar_pagina("login")
    
    with col2:
        if st.button("Registrarse", use_container_width=True):
            cambiar_pagina("registro")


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
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Registrarse", use_container_width=True):
            if nombre and email and password:
                response = requests.post(
                    f"{API_URL}/users/registro",
                    json={"nombre": nombre, "email": email, "password": password}
                )
                if response.status_code == 201:
                    st.success("Registro exitoso. Ya puedes iniciar sesión.")
                    cambiar_pagina("login")
                    st.rerun()
                else:
                    st.error("Error en el registro. El email puede estar en uso.")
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
    
    st.divider()
    
    if st.button("Cerrar sesión", use_container_width=True):
        cerrar_sesion()
        st.rerun()


def pagina_seleccionar_test():
    st.title("Seleccionar test")
    st.write("Próximamente: selección de bloque y tema")
    
    if st.button("Volver al menú"):
        cambiar_pagina("menu")
        st.rerun()


def pagina_progreso():
    st.title("Mi progreso")
    st.write("Próximamente: estadísticas de rendimiento")
    
    if st.button("Volver al menú"):
        cambiar_pagina("menu")
        st.rerun()


def pagina_historial():
    st.title("Historial de tests")
    st.write("Próximamente: lista de tests realizados")
    
    if st.button("Volver al menú"):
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
        "progreso": pagina_progreso,
        "historial": pagina_historial
    }
    
    pagina_actual = st.session_state.pagina
    
    if pagina_actual in paginas:
        paginas[pagina_actual]()
    else:
        pagina_inicio()


if __name__ == "__main__":
    main()