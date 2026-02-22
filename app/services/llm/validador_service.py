"""Servicio para validación de preguntas."""

import json
from typing import List, Optional
from anthropic import Anthropic
from app.config import settings


class ValidadorService:
    """Servicio para validar preguntas con Anthropic."""
    
    def __init__(self):
        self.anthropic_client = Anthropic(api_key=settings.anthropic_api_key)
    
    def validar(
        self,
        pregunta: dict,
        titulo_tema: str,
        nombre_bloque: str = None,
        nombre_temario: str = None,
        ejemplos_reales: Optional[List[dict]] = None
    ) -> dict:
        """Valida una pregunta usando Anthropic."""
        
        tipo_pregunta = self._detectar_tipo_pregunta(pregunta)
        contexto_bloque = self._construir_contexto(nombre_temario, nombre_bloque)
        ejemplos_texto = self._construir_ejemplos(ejemplos_reales)
        prompt = self._construir_prompt(
            pregunta, titulo_tema, nombre_temario, nombre_bloque,
            tipo_pregunta, contexto_bloque, ejemplos_texto
        )
        
        response = self.anthropic_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        contenido = response.content[0].text.strip()
        contenido = self._limpiar_json(contenido)
        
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
    
    def _detectar_tipo_pregunta(self, pregunta: dict) -> str:
        """Detecta si la pregunta pide la correcta o la incorrecta."""
        enunciado = pregunta.get("enunciado", "").lower()
        es_pregunta_incorrecta = "incorrecta" in enunciado or "no es" in enunciado or "no corresponde" in enunciado
        return "INCORRECTA" if es_pregunta_incorrecta else "CORRECTA"
    
    def _construir_contexto(self, nombre_temario: str, nombre_bloque: str) -> str:
        """Construye el contexto según temario y bloque."""
        contexto_bloque = ""
        
        # Contexto para Ayudantes de Museos
        if nombre_temario and "museos" in nombre_temario.lower():
            contexto_bloque = """
CONTEXTO DEL TEMARIO (Cuerpo de Ayudantes de Museos - Nivel C1):
- Las preguntas están contextualizadas en el ámbito de museos y patrimonio cultural
- Nivel técnico similar a otras oposiciones C1
"""
            if nombre_bloque and "legislación" in nombre_bloque.lower():
                contexto_bloque += """
CONTEXTO DEL BLOQUE (Legislación):
- Para temas generales: validar que el contenido sea correcto según la normativa vigente
- Para temas de patrimonio y museos, verificar referencias a:
  * Ley 16/1985 del Patrimonio Histórico Español
  * Reglamento de Museos de Titularidad Estatal (RD 620/1987)
  * Sistema Español de Museos (RD 1305/2009)
  * Convención UNESCO 1970, Convenio UNIDROIT 1995
  * Reglamentos europeos sobre tráfico de bienes culturales
  * Categorías de protección: BIC, Inventario General
  * Arts. 75-79 LPHE (infracciones y sanciones)
  * Arts. 321-324 CP (protección penal del patrimonio)
"""
        
        # Contexto para Auxiliar Administrativo
        elif nombre_temario and "auxiliar administrativo" in nombre_temario.lower():
            contexto_bloque = """
CONTEXTO DEL TEMARIO (Auxiliar Administrativo - Nivel C2):
- Las preguntas deben ser directas y de dificultad media
- No exigir detalles excesivamente técnicos
- Enfoque práctico
"""
            if nombre_bloque and "ofimática" in nombre_bloque.lower():
                contexto_bloque += """
CONTEXTO DEL BLOQUE (Actividad administrativa y ofimática):
- Para Microsoft 365: validar funciones comunes, no las muy avanzadas
- Para atención al ciudadano: protocolos y derechos básicos
- Para archivos: clasificación y ordenación estándar
- Si se pregunta sobre Windows será sobre la versión 11 y las preguntas de Microsoft 365 
serán sobre la versión de escritorio.
"""
        
        # Contexto para Técnico Auxiliar Informático
        else:
            if nombre_bloque:
                if "organización" in nombre_bloque.lower() or "estado" in nombre_bloque.lower():
                    contexto_bloque = """
CONTEXTO DEL BLOQUE (Organización del Estado / Administración):
- Las preguntas son sobre derecho constitucional, administrativo y normativa española
- "Derechos fundamentales" = arts. 15-29 CE (Sección 1ª del Capítulo II)
- "Derechos de los ciudadanos" = arts. 30-38 CE (Sección 2ª)
- "Principios rectores" = arts. 39-52 CE (Capítulo III)
"""
                elif "tecnología básica" in nombre_bloque.lower():
                    contexto_bloque = """
CONTEXTO DEL BLOQUE (Tecnología básica):
- Preguntas sobre hardware, software, estructuras de datos y sistemas
- Los datos técnicos deben ser precisos
"""
                elif "desarrollo de sistemas" in nombre_bloque.lower():
                    contexto_bloque = """
CONTEXTO DEL BLOQUE (Desarrollo de sistemas):
- Preguntas sobre programación, bases de datos, arquitecturas
- El código y sintaxis deben ser correctos
"""
                elif "sistemas y comunicaciones" in nombre_bloque.lower():
                    contexto_bloque = """
CONTEXTO DEL BLOQUE (Sistemas y comunicaciones):
- Preguntas sobre administración de sistemas, redes y seguridad
- Puertos y configuraciones deben ser correctos
"""
        
        return contexto_bloque
    
    def _construir_ejemplos(self, ejemplos_reales: Optional[List[dict]]) -> str:
        """Construye la sección de ejemplos."""
        if not ejemplos_reales or len(ejemplos_reales) == 0:
            return ""
        
        ejemplos_texto = """

EJEMPLOS DE PREGUNTAS REALES DE EXÁMENES ANTERIORES:
Usa estos ejemplos para calibrar el nivel de detalle y exigencia esperado.

"""
        for i, ej in enumerate(ejemplos_reales[:3], 1):
            ejemplos_texto += f"EJEMPLO {i}:\n"
            ejemplos_texto += f"Enunciado: {ej.get('enunciado', '')}\n"
            for j, op in enumerate(ej.get('opciones', [])):
                letra = chr(97 + j)
                marca = " (CORRECTA)" if op.get('correcta') else ""
                ejemplos_texto += f"  {letra}) {op.get('texto', '')}{marca}\n"
            ejemplos_texto += "\n"
        
        return ejemplos_texto
    
    def _construir_prompt(
        self,
        pregunta: dict,
        titulo_tema: str,
        nombre_temario: str,
        nombre_bloque: str,
        tipo_pregunta: str,
        contexto_bloque: str,
        ejemplos_texto: str
    ) -> str:
        """Construye el prompt para validar la pregunta."""
        es_pregunta_incorrecta = tipo_pregunta == "INCORRECTA"
        
        return f"""Eres un revisor experto de preguntas de oposiciones en España.

TEMARIO: {nombre_temario or "No especificado"}
BLOQUE: {nombre_bloque or "No especificado"}
TEMA: {titulo_tema}
{contexto_bloque}
{ejemplos_texto}
ESTRUCTURA DE LA PREGUNTA:
- Esta pregunta pide señalar la opción {tipo_pregunta}
- HAY UNA SOLA OPCIÓN MARCADA COMO CORRECTA (la que el usuario debe elegir)
- Las otras tres opciones son distractores
- {"La opción marcada como correcta ES la afirmación incorrecta/falsa que el usuario debe identificar" if es_pregunta_incorrecta else "La opción marcada como correcta ES la afirmación verdadera"}
- {"Las opciones NO marcadas son afirmaciones verdaderas que actúan como distractores" if es_pregunta_incorrecta else "Las opciones NO marcadas son afirmaciones falsas que actúan como distractores"}

PREGUNTA A EVALUAR:
{json.dumps(pregunta, ensure_ascii=False, indent=2)}

CRITERIOS DE EVALUACIÓN:
1. ¿El enunciado es claro para un opositor?
2. ¿La opción marcada como correcta es realmente la que el usuario debe elegir?
3. ¿Hay errores factuales graves en la opción marcada como correcta?
4. ¿Podría haber más de una respuesta válida? (esto sí sería un problema)
5. ¿El nivel de detalle es apropiado para el nivel del temario?

IMPORTANTE: 
- Sé pragmático. Si la pregunta funciona bien en un contexto de examen, es válida.
- No marques como problema que los distractores sean incorrectos (o correctos en preguntas de "señale la incorrecta").
- Solo marca como inválida si hay un error factual grave en LA OPCIÓN MARCADA COMO CORRECTA.

FORMATO DE RESPUESTA (solo JSON):
{{
  "valida": true o false,
  "confianza": número entre 0.0 y 1.0,
  "problemas": ["solo problemas graves que invalidan la pregunta"] o [],
  "sugerencias": ["mejoras opcionales menores"] o []
}}"""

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