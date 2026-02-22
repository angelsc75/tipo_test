"""Servicio para generación de preguntas."""

import json
from typing import List, Optional
from openai import OpenAI
from app.config import settings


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
        
        contexto_bloque = self._construir_contexto(nombre_temario, nombre_bloque)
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
    
    def _construir_contexto(self, nombre_temario: str, nombre_bloque: str) -> str:
        """Construye el contexto según temario y bloque."""
        contexto_bloque = ""
        
        # Contexto para Ayudantes de Museos
        if nombre_temario and "museos" in nombre_temario.lower():
            contexto_bloque = """
CONTEXTO DEL TEMARIO (Cuerpo de Ayudantes de Museos - Nivel C1):
- Las preguntas deben contextualizarse en el ámbito de museos y patrimonio cultural
- Nivel técnico, similar a otras oposiciones C1
- Combinar conocimientos generales de administración con especialización cultural
"""
            if nombre_bloque and "legislación" in nombre_bloque.lower():
                contexto_bloque += """
CONTEXTO DEL BLOQUE (Legislación):
- Para temas generales (Constitución, procedimiento, EBEP, UE, transparencia, igualdad):
  * Contextualizar con ejemplos del ámbito cultural cuando sea posible
  * Mencionar competencias culturales del Estado y CC.AA.
  * Incluir referencias a la organización del Ministerio de Cultura
  
- Para temas específicos de patrimonio y museos (temas 12-16):
  * Legislación clave:
    - Ley 16/1985, de 25 de junio, del Patrimonio Histórico Español (LPHE)
    - Real Decreto 111/1986, de desarrollo parcial de la LPHE
    - Reglamento de Museos de Titularidad Estatal (RD 620/1987)
    - Real Decreto 1305/2009, Sistema Español de Museos
  * Normativa de tráfico de bienes culturales:
    - Convención UNESCO 1970 (tráfico ilícito)
    - Convenio UNIDROIT 1995
    - Reglamento (CE) 116/2009 exportación bienes culturales
    - Reglamento (UE) 2019/880 importación bienes culturales
  * Mecenazgo y fomento:
    - Ley 49/2002 régimen fiscal entidades sin fines lucrativos
    - Garantía del Estado para exposiciones temporales
  * Categorías de protección:
    - Bienes de Interés Cultural (BIC)
    - Bienes incluidos en el Inventario General
    - Bienes del Patrimonio Documental y Bibliográfico
  * Infracciones y sanciones: arts. 75-79 LPHE
  * Protección penal: arts. 321-324 Código Penal
"""
        
        # Contexto para Auxiliar Administrativo
        elif nombre_temario and "auxiliar administrativo" in nombre_temario.lower():
            contexto_bloque = """
CONTEXTO DEL TEMARIO (Auxiliar Administrativo - Nivel C2):
- Las preguntas deben ser directas y claras
- Nivel de dificultad medio (no excesivamente técnico)
- Enfoque práctico en procedimientos y uso de herramientas
"""
            if nombre_bloque and "organización" in nombre_bloque.lower():
                contexto_bloque += """
CONTEXTO DEL BLOQUE (Organización pública):
- Preguntas sobre Constitución, instituciones, procedimiento administrativo
- Incluir artículos y plazos pero sin excesivo detalle
- Enfocarse en lo más preguntado en exámenes anteriores
"""
            elif nombre_bloque and "ofimática" in nombre_bloque.lower():
                contexto_bloque += """
CONTEXTO DEL BLOQUE (Actividad administrativa y ofimática):
- Para temas de atención al ciudadano: protocolos, derechos, accesibilidad
- Para temas de archivo y documentos: tipos, clasificación, conservación
- Para temas de Microsoft 365 (Word, Excel, Access, Outlook):
  * Funciones de menús y barras de herramientas
  * Atajos de teclado comunes
  * Formatos de archivo
  * Operaciones básicas y frecuentes
  * NO preguntar por funciones muy avanzadas o poco usadas
- La versión de Windows es la 11 y la de Microsoft 365 es la de escritorio.
- Para Internet: navegadores, protocolos básicos, seguridad elemental
"""
        
        # Contexto para Técnico Auxiliar Informático
        else:
            if nombre_bloque:
                if "organización" in nombre_bloque.lower() or "estado" in nombre_bloque.lower():
                    contexto_bloque = """
CONTEXTO DEL BLOQUE (Organización del Estado / Administración):
- Preguntas sobre derecho constitucional, administrativo y normativa española
- Incluir preguntas sobre artículos específicos, plazos, composición de órganos
- Usar terminología jurídica precisa
- Preguntar por leyes concretas (Ley 39/2015, Ley 40/2015, EBEP, etc.)
"""
                elif "tecnología básica" in nombre_bloque.lower():
                    contexto_bloque = """
CONTEXTO DEL BLOQUE (Tecnología básica):
- Preguntas sobre hardware, software, estructuras de datos y sistemas
- Incluir preguntas sobre arquitecturas, componentes, formatos, estándares
- Los datos técnicos (capacidades, velocidades) deben ser precisos y actuales
- Preguntar por siglas y su significado (RAM, SSD, RAID, etc.)
"""
                elif "desarrollo de sistemas" in nombre_bloque.lower():
                    contexto_bloque = """
CONTEXTO DEL BLOQUE (Desarrollo de sistemas):
- Preguntas sobre programación, bases de datos, arquitecturas de software
- Incluir preguntas sobre SQL, patrones de diseño, UML, Java EE/.NET, desarrollo web
- El código y sintaxis en las opciones deben ser correctos
- Preguntar por conceptos de POO, normalización, metodologías ágiles
"""
                elif "sistemas y comunicaciones" in nombre_bloque.lower():
                    contexto_bloque = """
CONTEXTO DEL BLOQUE (Sistemas y comunicaciones):
- Preguntas sobre administración de sistemas, redes y seguridad
- Incluir preguntas sobre TCP/IP, modelo OSI, protocolos, puertos, comandos
- Los puertos estándar y configuraciones deben ser correctos
- Preguntar por seguridad, cifrado, VPN, firewalls
"""
        
        return contexto_bloque
    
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