"""Coordinador de servicios LLM."""

from .conceptos_service import ConceptosService
from .generador_service import GeneradorService
from .validador_service import ValidadorService


class LLMService:
    """Servicio principal que coordina todas las operaciones con LLM."""
    
    def __init__(self):
        self.conceptos = ConceptosService()
        self.generador = GeneradorService()
        self.validador = ValidadorService()
    
    def extraer_conceptos(self, titulo_tema: str, nombre_bloque: str = None, nombre_temario: str = None) -> dict:
        """Extrae conceptos clave de un tema."""
        return self.conceptos.extraer(titulo_tema, nombre_bloque, nombre_temario)
    
    def generar_preguntas(self, titulo_tema: str, conceptos: list, nombre_bloque: str = None, nombre_temario: str = None, ejemplos_reales: list = None, num_preguntas: int = 10, num_opciones: int = 4) -> list:
        """Genera preguntas para un tema."""
        return self.generador.generar(titulo_tema, conceptos, nombre_bloque, nombre_temario, ejemplos_reales, num_preguntas, num_opciones)
    
    def validar_pregunta(self, pregunta: dict, titulo_tema: str, nombre_bloque: str = None, nombre_temario: str = None, ejemplos_reales: list = None) -> dict:
        """Valida una pregunta."""
        return self.validador.validar(pregunta, titulo_tema, nombre_bloque, nombre_temario, ejemplos_reales)


# Instancia global
llm_service = LLMService()