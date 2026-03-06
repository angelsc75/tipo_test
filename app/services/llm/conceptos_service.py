"""Servicio para extracción de conceptos clave."""

import json
from openai import OpenAI
from app.config import settings
from app.services.llm.contextos import obtener_contexto


class ConceptosService:
    """Servicio para extraer conceptos clave de temas."""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
    
    def extraer(self, titulo_tema: str, nombre_bloque: str = None, nombre_temario: str = None) -> dict:
        """Analiza el título del tema y extrae conceptos clave proporcionalmente."""
        
        contexto = obtener_contexto(nombre_temario, nombre_bloque, "conceptos")
        prompt = self._construir_prompt(titulo_tema, nombre_temario, nombre_bloque, contexto)
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        contenido = response.choices[0].message.content.strip()
        contenido = self._limpiar_json(contenido)
        
        try:
            resultado = json.loads(contenido)
        except json.JSONDecodeError as e:
            print(f"Error parseando JSON: {e}")
            print(f"Contenido recibido: {contenido}")
            raise ValueError(f"OpenAI no devolvió JSON válido: {contenido[:100]}")
        
        return resultado
    
    def _construir_prompt(self, titulo_tema: str, nombre_temario: str, nombre_bloque: str, contexto: str) -> str:
        """Construye el prompt para extraer conceptos."""
        return f"""Eres un experto en preparación de oposiciones en España.

TEMARIO: {nombre_temario or "No especificado"}
BLOQUE: {nombre_bloque or "No especificado"}
TÍTULO DEL TEMA: {titulo_tema}
{contexto}
TAREA:
1. Analiza el título e identifica los epígrafes o subtemas que contiene
2. Para cada epígrafe, genera los conceptos clave que un opositor debe dominar
3. Ajusta el número de conceptos según la importancia y densidad de cada epígrafe

CRITERIOS:
- Epígrafes amplios o con muchos subapartados → más conceptos (5-8)
- Epígrafes simples o concretos → menos conceptos (2-4)
- Total de conceptos: entre 8 y 25 según la complejidad del tema

FORMATO DE RESPUESTA (solo JSON):
{{
  "analisis": {{
    "num_epigrafes": 3,
    "epigrafes": ["Epígrafe 1", "Epígrafe 2", "Epígrafe 3"]
  }},
  "conceptos_por_epigrafe": {{
    "Epígrafe 1": ["concepto 1", "concepto 2", "concepto 3"],
    "Epígrafe 2": ["concepto 4", "concepto 5"],
    "Epígrafe 3": ["concepto 6", "concepto 7", "concepto 8"]
  }},
  "total_conceptos": 8,
  "conceptos": ["concepto 1", "concepto 2", "concepto 3", "concepto 4", "concepto 5", "concepto 6", "concepto 7", "concepto 8"]
}}"""

    def _limpiar_json(self, contenido: str) -> str:
        """Limpia el contenido si viene con markdown."""
        if contenido.startswith("```"):
            lineas = contenido.split("\n")
            contenido = "\n".join(lineas[1:-1])
            if contenido.startswith("json"):
                contenido = contenido[4:].strip()
        return contenido