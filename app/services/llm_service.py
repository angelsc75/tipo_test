from openai import OpenAI
from anthropic import Anthropic
from typing import List, Optional
import json

from app.config import settings


class LLMService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
        self.anthropic_client = Anthropic(api_key=settings.anthropic_api_key)

    def extraer_conceptos(self, titulo_tema: str, num_conceptos: int = 12) -> List[str]:
        """Extrae conceptos clave de un tema usando OpenAI."""
        
        prompt = f"""Eres un experto en preparación de oposiciones en España.

Para el siguiente tema de oposición, identifica los {num_conceptos} conceptos clave que un opositor debe dominar. 

Tema: {titulo_tema}

Devuelve SOLO una lista JSON con los conceptos, sin explicaciones adicionales.
Ejemplo de formato: ["concepto 1", "concepto 2", "concepto 3"]"""

        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        contenido = response.choices[0].message.content.strip()
        conceptos = json.loads(contenido)
        
        return conceptos

    def generar_preguntas(
        self,
        titulo_tema: str,
        conceptos: List[str],
        ejemplos_reales: Optional[List[dict]] = None,
        num_preguntas: int = 10,
        num_opciones: int = 4
    ) -> List[dict]:
        """Genera preguntas tipo test usando OpenAI."""

        ejemplos_texto = ""
        if ejemplos_reales:
            ejemplos_texto = "\n\nEJEMPLOS DE PREGUNTAS REALES DE EXÁMENES ANTERIORES:\n"
            for i, ej in enumerate(ejemplos_reales, 1):
                ejemplos_texto += f"\n{i}. {ej['enunciado']}\n"
                for j, op in enumerate(ej['opciones']):
                    marca = "✓" if op.get('correcta') else " "
                    ejemplos_texto += f"   {chr(97+j)}) [{marca}] {op['texto']}\n"

        prompt = f"""Eres un experto en preparación de oposiciones en España.

Genera {num_preguntas} preguntas tipo test sobre el siguiente tema, cubriendo los conceptos clave indicados.

TEMA: {titulo_tema}

CONCEPTOS CLAVE A CUBRIR:
{json.dumps(conceptos, ensure_ascii=False, indent=2)}
{ejemplos_texto}

REQUISITOS:
- Cada pregunta debe tener exactamente {num_opciones} opciones
- Solo UNA opción correcta por pregunta
- Las opciones incorrectas deben ser plausibles, no obviamente falsas
- Imita el estilo y dificultad de los ejemplos si se proporcionan
- Incluye el concepto clave que evalúa cada pregunta

Devuelve SOLO un JSON con este formato exacto:
[
  {{
    "enunciado": "texto de la pregunta",
    "opciones": [
      {{"texto": "opción a", "correcta": false}},
      {{"texto": "opción b", "correcta": true}},
      {{"texto": "opción c", "correcta": false}},
      {{"texto": "opción d", "correcta": false}}
    ],
    "explicacion": "breve explicación de la respuesta correcta",
    "concepto_clave": "concepto que evalúa"
  }}
]"""

        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        contenido = response.choices[0].message.content.strip()
        
        # Limpiar si viene con markdown
        if contenido.startswith("```"):
            contenido = contenido.split("```")[1]
            if contenido.startswith("json"):
                contenido = contenido[4:]
        
        preguntas = json.loads(contenido)
        
        return preguntas

    def validar_pregunta(self, pregunta: dict, titulo_tema: str) -> dict:
        """Valida una pregunta usando Anthropic."""

        prompt = f"""Eres un revisor experto de preguntas de oposiciones.

Evalúa la siguiente pregunta tipo test para el tema "{titulo_tema}".

PREGUNTA:
{json.dumps(pregunta, ensure_ascii=False, indent=2)}

Analiza:
1. ¿El enunciado es claro y sin ambigüedades?
2. ¿La respuesta marcada como correcta es inequívocamente correcta?
3. ¿Las opciones incorrectas son claramente incorrectas?
4. ¿Hay algún error factual?
5. ¿El nivel de dificultad es apropiado para una oposición?

Devuelve SOLO un JSON con este formato:
{{
  "valida": true/false,
  "confianza": 0.0-1.0,
  "problemas": ["lista de problemas encontrados"] o [],
  "sugerencias": ["mejoras opcionales"] o []
}}"""

        response = self.anthropic_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        contenido = response.content[0].text.strip()
        
        # Limpiar si viene con markdown
        if contenido.startswith("```"):
            contenido = contenido.split("```")[1]
            if contenido.startswith("json"):
                contenido = contenido[4:]
        
        resultado = json.loads(contenido)
        
        return resultado

    def generar_feedback(
        self,
        resultados: List[dict],
        puntuacion: float
    ) -> str:
        """Genera feedback personalizado sobre el rendimiento."""

        prompt = f"""Eres un tutor de oposiciones amable y motivador.

El alumno ha completado un test con los siguientes resultados:
- Puntuación: {puntuacion:.1f}%
- Detalle de respuestas:
{json.dumps(resultados, ensure_ascii=False, indent=2)}

Genera un feedback breve (3-4 frases) que:
1. Reconozca el esfuerzo
2. Destaque puntos fuertes si los hay
3. Identifique áreas de mejora
4. Motive a seguir practicando

Sé conciso y directo."""

        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        return response.choices[0].message.content.strip()


# Instancia global
llm_service = LLMService()