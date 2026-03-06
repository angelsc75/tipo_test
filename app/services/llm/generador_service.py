"""Servicio para generación de preguntas."""

import json
from typing import List, Optional
from openai import OpenAI
from app.config import settings
from app.services.llm.contextos import obtener_contexto


class GeneradorService:
    """Servicio para generar preguntas tipo test."""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
    
    def generar(
        self,
        titulo_tema: str,
        conceptos: List[str],
        nombre_bloque: str = None,
        nombre_temario: str = None,
        ejemplos_reales: Optional[List[dict]] = None,
        num_preguntas: int = 10,
        num_opciones: int = 4
    ) -> List[dict]:
        """Genera preguntas tipo test usando OpenAI."""
        
        contexto_bloque = obtener_contexto(nombre_temario, nombre_bloque, "generador")
        ejemplos_texto = self._construir_ejemplos(ejemplos_reales)
        prompt = self._construir_prompt(
            titulo_tema, conceptos, nombre_temario, nombre_bloque,
            contexto_bloque, ejemplos_texto, num_preguntas, num_opciones
        )
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        contenido = response.choices[0].message.content.strip()
        contenido = self._limpiar_json(contenido)
        
        try:
            preguntas = json.loads(contenido)
        except json.JSONDecodeError as e:
            print(f"Error parseando JSON: {e}")
            print(f"Contenido recibido: {contenido[:500]}")
            raise ValueError(f"OpenAI no devolvió JSON válido")
        
        return preguntas
    
    def _construir_ejemplos(self, ejemplos_reales: Optional[List[dict]]) -> str:
        """Construye la sección de ejemplos."""
        if not ejemplos_reales or len(ejemplos_reales) == 0:
            return ""
        
        ejemplos_texto = "\n\n--- EJEMPLOS DE PREGUNTAS REALES DE EXÁMENES ANTERIORES ---\nImita el estilo, formato y nivel de dificultad de estas preguntas:\n"
        for i, ej in enumerate(ejemplos_reales, 1):
            ejemplos_texto += f"\nEJEMPLO {i}:\n"
            ejemplos_texto += f"Enunciado: {ej.get('enunciado', '')}\n"
            ejemplos_texto += "Opciones:\n"
            for j, op in enumerate(ej.get('opciones', [])):
                letra = chr(97 + j)
                marca = " (CORRECTA)" if op.get('correcta') else ""
                ejemplos_texto += f"  {letra}) {op.get('texto', '')}{marca}\n"
        ejemplos_texto += "\n--- FIN DE EJEMPLOS ---\n"
        
        return ejemplos_texto
    
    def _construir_prompt(
        self,
        titulo_tema: str,
        conceptos: List[str],
        nombre_temario: str,
        nombre_bloque: str,
        contexto_bloque: str,
        ejemplos_texto: str,
        num_preguntas: int,
        num_opciones: int
    ) -> str:
        """Construye el prompt para generar preguntas."""
        return f"""Eres un experto en preparación de oposiciones en España.

TEMARIO: {nombre_temario or "No especificado"}
BLOQUE: {nombre_bloque or "No especificado"}
TEMA: {titulo_tema}
{contexto_bloque}
CONCEPTOS CLAVE QUE DEBES CUBRIR:
{json.dumps(conceptos, ensure_ascii=False, indent=2)}
{ejemplos_texto}
INSTRUCCIONES:
1. Genera {num_preguntas} preguntas tipo test sobre el tema indicado
2. Cada pregunta debe tener exactamente {num_opciones} opciones
3. Solo UNA opción correcta por pregunta
4. Las opciones incorrectas deben ser plausibles y realistas, no obviamente falsas
5. Varía el tipo de preguntas: algunas afirmativas, algunas negativas (señale la INCORRECTA), algunas sobre datos específicos
6. Cada pregunta debe cubrir uno de los conceptos clave proporcionados
7. Si hay ejemplos, imita su estilo y nivel de dificultad
8. Adapta el lenguaje y dificultad al nivel del temario

FORMATO DE RESPUESTA:
Devuelve SOLO un array JSON válido con este formato exacto, sin texto adicional:
[
  {{
    "enunciado": "texto de la pregunta",
    "opciones": [
      {{"texto": "opción a", "correcta": false}},
      {{"texto": "opción b", "correcta": true}},
      {{"texto": "opción c", "correcta": false}},
      {{"texto": "opción d", "correcta": false}}
    ],
    "explicacion": "breve explicación de por qué la respuesta correcta es correcta",
    "concepto_clave": "concepto que evalúa esta pregunta"
  }}
]"""

    def _limpiar_json(self, contenido: str) -> str:
        """Limpia el contenido si viene con markdown."""
        if contenido.startswith("```"):
            lineas = contenido.split("\n")
            inicio = 1 if lineas[0].startswith("```") else 0
            fin = len(lineas) - 1 if lineas[-1] == "```" else len(lineas)
            contenido = "\n".join(lineas[inicio:fin])
            if contenido.startswith("json"):
                contenido = contenido[4:].strip()
        return contenido