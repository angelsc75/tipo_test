"""
Tipo Test - Frontend Streamlit
Aplicación para preparar exámenes con tests personalizados.
"""

import streamlit as st
# Imports de utilidades
from utils.session import inicializar_sesion

# Imports de páginas
from pages.inicio import pagina_inicio
from pages.login import pagina_login
from pages.registro import pagina_registro
from pages.menu import pagina_menu
from pages.seleccionar_test import pagina_seleccionar_test
from pages.hacer_test import pagina_hacer_test
from pages.confirmar_finalizar import pagina_confirmar_finalizar
from pages.resultados import pagina_resultados
from pages.progreso import pagina_progreso
from pages.historial import pagina_historial
from pages.admin import pagina_admin

# Configuración de la página
st.set_page_config(
    page_title="Tipo Test",
    page_icon="images/logo.png",
    layout="centered"
)
st.sidebar.image("images/logo.png", width=200)




def main():
    """Función principal de la aplicación."""
    
    # Inicializar sesión
    inicializar_sesion()
    
    # Router de páginas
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
    
    # Obtener página actual
    pagina_actual = st.session_state.pagina
    
    # Renderizar página
    if pagina_actual in paginas:
        paginas[pagina_actual]()
    else:
        pagina_inicio()


if __name__ == "__main__":
    main()