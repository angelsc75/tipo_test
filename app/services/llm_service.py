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
        
        # Limpiar si viene con markdown
        if contenido.startswith("```"):
            lineas = contenido.split("\n")
            contenido = "\n".join(lineas[1:-1])
        
        try:
            conceptos = json.loads(contenido)
        except json.JSONDecodeError as e:
            print(f"Error parseando JSON: {e}")
            print(f"Contenido recibido: {contenido}")
            raise ValueError(f"OpenAI no devolvió JSON válido: {contenido[:100]}")
        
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

        # Construir sección de ejemplos si hay
        ejemplos_texto = ""
        if ejemplos_reales and len(ejemplos_reales) > 0:
            ejemplos_texto = "\n\n--- EJEMPLOS DE PREGUNTAS REALES DE EXÁMENES ANTERIORES ---\nImita el estilo, formato y nivel de dificultad de estas preguntas:\n"
            for i, ej in enumerate(ejemplos_reales, 1):
                ejemplos_texto += f"\nEJEMPLO {i}:\n"
                ejemplos_texto += f"Enunciado: {ej.get('enunciado', '')}\n"
                ejemplos_texto += "Opciones:\n"
                for j, op in enumerate(ej.get('opciones', [])):
                    letra = chr(97 + j)  # a, b, c, d
                    marca = " (CORRECTA)" if op.get('correcta') else ""
                    ejemplos_texto += f"  {letra}) {op.get('texto', '')}{marca}\n"
            ejemplos_texto += "\n--- FIN DE EJEMPLOS ---\n"

        prompt = f"""Eres un experto en preparación de oposiciones en España, especializado en crear preguntas tipo test de alta calidad.

TEMA: {titulo_tema}

CONCEPTOS CLAVE QUE DEBES CUBRIR:
{json.dumps(conceptos, ensure_ascii=False, indent=2)}
{ejemplos_texto}
INSTRUCCIONES:
1. Genera {num_preguntas} preguntas tipo test sobre el tema indicado
2. Cada pregunta debe tener exactamente {num_opciones} opciones
3. Solo UNA opción correcta por pregunta
4. Las opciones incorrectas deben ser plausibles y realistas, no obviamente falsas
5. Varía el tipo de preguntas: algunas afirmativas, algunas negativas (señale la INCORRECTA), algunas sobre artículos específicos
6. Incluye preguntas sobre plazos, números, composición de órganos cuando sea relevante
7. Cada pregunta debe cubrir uno de los conceptos clave proporcionados
8. Si hay ejemplos, imita su estilo y nivel de dificultad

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

        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        contenido = response.choices[0].message.content.strip()
        
        # Limpiar si viene con markdown
        if contenido.startswith("```"):
            lineas = contenido.split("\n")
            # Encontrar líneas entre ``` y ```
            inicio = 1 if lineas[0].startswith("```") else 0
            fin = len(lineas) - 1 if lineas[-1] == "```" else len(lineas)
            contenido = "\n".join(lineas[inicio:fin])
            if contenido.startswith("json"):
                contenido = contenido[4:].strip()
        
        try:
            preguntas = json.loads(contenido)
        except json.JSONDecodeError as e:
            print(f"Error parseando JSON: {e}")
            print(f"Contenido recibido: {contenido[:500]}")
            raise ValueError(f"OpenAI no devolvió JSON válido")
        
        return preguntas

    def validar_pregunta(self, pregunta: dict, titulo_tema: str) -> dict:
        """Valida una pregunta usando Anthropic."""

        prompt = f"""Eres un revisor experto de preguntas de oposiciones en España. Tienes amplio conocimiento de Derecho Constitucional y administrativo.

    CONTEXTO IMPORTANTE:
    - Las preguntas son para oposiciones, donde se usa terminología jurídica precisa
    - "Derechos fundamentales" se refiere específicamente a los arts. 15-29 CE (Sección 1ª del Capítulo II)
    - "Derechos de los ciudadanos" son los arts. 30-38 CE (Sección 2ª)
    - "Principios rectores" son los arts. 39-52 CE (Capítulo III)
    - Esta distinción es clave en oposiciones y las preguntas que la evalúan son válidas

    PREGUNTA A EVALUAR (Tema: "{titulo_tema}"):
    {json.dumps(pregunta, ensure_ascii=False, indent=2)}

    CRITERIOS DE EVALUACIÓN:
    1. ¿El enunciado es claro para un opositor?
    2. ¿La respuesta correcta es jurídicamente correcta?
    3. ¿Las opciones incorrectas son claramente incorrectas?
    4. ¿Hay errores factuales graves (artículos mal citados, datos incorrectos)?
    5. ¿Podría haber más de una respuesta correcta? (esto sí sería un problema)

    IMPORTANTE: 
    - Sé pragmático. Si la pregunta funciona bien en un contexto de examen, es válida.
    - No marques como problema distinciones técnicas que son precisamente lo que se evalúa.
    - Solo marca como inválida si hay un error factual grave o ambigüedad real.
    - Ten en cuenta que hay preguntas que están redactadas en negativo (señale la INCORRECTA)

    FORMATO DE RESPUESTA (solo JSON):
    {{
    "valida": true o false,
    "confianza": número entre 0.0 y 1.0,
    "problemas": ["solo problemas graves que invalidan la pregunta"] o [],
    "sugerencias": ["mejoras opcionales menores"] o []
    }}"""

        response = self.anthropic_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        contenido = response.content[0].text.strip()
        
        # Limpiar si viene con markdown
        if contenido.startswith("```"):
            lineas = contenido.split("\n")
            inicio = 1 if lineas[0].startswith("```") else 0
            fin = len(lineas) - 1 if lineas[-1] == "```" else len(lineas)
            contenido = "\n".join(lineas[inicio:fin])
            if contenido.startswith("json"):
                contenido = contenido[4:].strip()
        
        try:
            resultado = json.loads(contenido)
        except json.JSONDecodeError as e:
            print(f"Error parseando validación: {e}")
            resultado = {
                "valida": True,
                "confianza": 0.5,
                "problemas": ["No se pudo parsear la respuesta del validador"],
                "sugerencias": []
            }
        
        return resultado

    def generar_feedback(
        self,
        resultados: List[dict],
        puntuacion: float
    ) -> str:
        """Genera feedback personalizado sobre el rendimiento."""

        # Analizar patrones de errores
        conceptos_fallados = [r.get("concepto", "") for r in resultados if not r.get("correcta")]
        conceptos_acertados = [r.get("concepto", "") for r in resultados if r.get("correcta")]

        prompt = f"""Eres un tutor de oposiciones amable, profesional y motivador.

El alumno ha completado un test con estos resultados:
- Puntuación: {puntuacion:.1f}%
- Preguntas acertadas: {len(conceptos_acertados)}
- Preguntas falladas: {len(conceptos_fallados)}
- Conceptos con errores: {', '.join(conceptos_fallados[:5]) if conceptos_fallados else 'Ninguno'}

Genera un feedback breve (3-4 frases) que:
1. Reconozca el esfuerzo realizado
2. Si hay aciertos, destaque los puntos fuertes
3. Si hay errores, identifique áreas de mejora sin ser negativo
4. Motive a seguir practicando con un mensaje positivo

Sé conciso, directo y empático. No uses listas, escribe en prosa natural."""

        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        return response.choices[0].message.content.strip()


# Instancia global
llm_service = LLMService()