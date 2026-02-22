"""Servicio para extracción de conceptos clave."""

import json
from openai import OpenAI
from app.config import settings


class ConceptosService:
    """Servicio para extraer conceptos clave de temas."""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
    
    def extraer(self, titulo_tema: str, nombre_bloque: str = None, nombre_temario: str = None) -> dict:
        """Analiza el título del tema y extrae conceptos clave proporcionalmente."""
        
        contexto = self._construir_contexto(nombre_temario, nombre_bloque)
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
    
    def _construir_contexto(self, nombre_temario: str, nombre_bloque: str) -> str:
        """Construye el contexto según temario y bloque."""
        contexto = ""
        
        # Contexto para Ayudantes de Museos
        if nombre_temario and "museos" in nombre_temario.lower():
            contexto = """
CONTEXTO DEL TEMARIO (Cuerpo de Ayudantes de Museos):
- Oposiciones de nivel C1 (técnico)
- Enfoque en legislación aplicada al ámbito cultural y museístico
- Las preguntas deben contextualizarse en el ámbito de museos, patrimonio histórico y bienes culturales
"""
            if nombre_bloque and "legislación" in nombre_bloque.lower():
                contexto += """
CONTEXTO DEL BLOQUE (Legislación):
- Para temas generales (Constitución, procedimiento administrativo, EBEP, etc.):
  * Aplicar ejemplos del ámbito cultural cuando sea posible
  * Mencionar competencias en materia de cultura y patrimonio
  * Incluir referencias a la organización del Ministerio de Cultura
  
- Para temas específicos de patrimonio y museos (temas 12-16):
  * Ley 16/1985, de 25 de junio, del Patrimonio Histórico Español
  * Real Decreto 111/1986, de desarrollo de la Ley de PHE
  * Reglamento de Museos de Titularidad Estatal (RD 620/1987)
  * Sistema Español de Museos
  * Convención UNESCO 1970 sobre tráfico ilícito
  * Convenio UNIDROIT 1995
  * Reglamento (CE) 116/2009 sobre exportación de bienes culturales
  * Ley 9/2014 General de Telecomunicaciones (garantía del Estado)
  * Ley 49/2002 de régimen fiscal de entidades sin fines lucrativos (mecenazgo)
  * Categorías de protección: BIC, Inventario General, otros
  * Infracciones y sanciones en materia de patrimonio
"""
        
        # Contexto para Auxiliar Administrativo
        elif nombre_temario and "auxiliar administrativo" in nombre_temario.lower():
            contexto = """
CONTEXTO DEL TEMARIO (Auxiliar Administrativo del Estado):
- Oposiciones de nivel C2 (grupo más básico)
- Preguntas más directas y menos técnicas que Técnico Auxiliar Informático
- Enfoque práctico en procedimientos administrativos y ofimática
"""
            if nombre_bloque and "organización" in nombre_bloque.lower():
                contexto += """
CONTEXTO DEL BLOQUE (Organización pública):
- Preguntas sobre Constitución, instituciones, procedimiento administrativo
- Incluir artículos y plazos pero sin excesivo detalle técnico
- Enfoque en lo más preguntado en exámenes: plazos, composición órganos, competencias
- "Derechos fundamentales" = arts. 15-29 CE
- "Derechos de los ciudadanos" = arts. 30-38 CE
"""
            elif nombre_bloque and "ofimática" in nombre_bloque.lower():
                contexto += """
CONTEXTO DEL BLOQUE (Actividad administrativa y ofimática):
- Este bloque se centra en: atención al ciudadano, documentos/archivos, y herramientas Office 365
- Para temas de Office (Word, Excel, Access, Outlook): enfócate en funciones prácticas de uso diario
- No profundizar en aspectos técnicos avanzados
"""
        
        # Contexto para Técnico Auxiliar Informático
        elif nombre_temario and "técnico" in nombre_temario.lower():
            contexto = """
CONTEXTO DEL TEMARIO (Técnico Auxiliar de Informática):
- Oposiciones de nivel C1 (técnico)
- Preguntas más técnicas y detalladas
- Requiere conocimiento profundo de tecnología y normativa
"""
            if nombre_bloque and "organización" in nombre_bloque.lower():
                contexto += """
CONTEXTO DEL BLOQUE (Organización del Estado y Administración electrónica):
- Preguntas sobre derecho constitucional, administrativo y normativa española
- Incluir artículos específicos, plazos, composición de órganos
- "Derechos fundamentales" = arts. 15-29 CE (Sección 1ª del Capítulo II)
- "Derechos de los ciudadanos" = arts. 30-38 CE (Sección 2ª)
- "Principios rectores" = arts. 39-52 CE (Capítulo III)
- Incluir normativa de administración electrónica (Ley 39/2015, Ley 40/2015, ENS, ENI)
"""
            elif "tecnología básica" in nombre_bloque.lower():
                contexto += """
CONTEXTO DEL BLOQUE (Tecnología básica):
- Hardware, software, estructuras de datos y sistemas
- Arquitecturas, componentes, formatos, estándares
- Datos técnicos precisos (capacidades, velocidades)
"""
            elif "desarrollo de sistemas" in nombre_bloque.lower():
                contexto += """
CONTEXTO DEL BLOQUE (Desarrollo de sistemas):
- Programación, bases de datos, arquitecturas de software
- SQL, patrones de diseño, UML, Java EE/.NET, desarrollo web
- Conceptos de POO, normalización, metodologías ágiles
"""
            elif "sistemas y comunicaciones" in nombre_bloque.lower():
                contexto += """
CONTEXTO DEL BLOQUE (Sistemas y comunicaciones):
- Administración de sistemas, redes y seguridad
- TCP/IP, modelo OSI, protocolos, puertos, comandos
- Seguridad, cifrado, VPN, firewalls
"""
        
        return contexto
    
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