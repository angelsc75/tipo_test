from openai import OpenAI
from anthropic import Anthropic
from typing import List, Optional
import json

from app.config import settings


class LLMService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
        self.anthropic_client = Anthropic(api_key=settings.anthropic_api_key)

    def extraer_conceptos(self, titulo_tema: str, nombre_bloque: str = None, nombre_temario: str = None) -> dict:
        """Analiza el título del tema y extrae conceptos clave proporcionalmente."""
        
        # Contexto según temario y bloque
        
        contexto = ""
        
        if nombre_temario and "auxiliar administrativo" in nombre_temario.lower():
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
    - Este bloque se centra en: atención al ciudadano, documentos/archivos, y herramientas Microsoft 365
    - Para temas de Office (Word, Excel, Access, Outlook): enfócate en funciones prácticas de uso diario
    - La versión de Windows es la 11 y la de Microsoft 365 es la de escritorio.
    - No profundizar en aspectos técnicos avanzados
    """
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

        prompt = f"""Eres un experto en preparación de oposiciones en España.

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
            if contenido.startswith("json"):
                contenido = contenido[4:].strip()
        
        try:
            resultado = json.loads(contenido)
        except json.JSONDecodeError as e:
            print(f"Error parseando JSON: {e}")
            print(f"Contenido recibido: {contenido}")
            raise ValueError(f"OpenAI no devolvió JSON válido: {contenido[:100]}")
        
        return resultado

    def generar_preguntas(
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

        # Contexto según temario y bloque
        contexto_bloque = ""
        
        # Detectar si es Auxiliar Administrativo
        es_aux_admin = nombre_temario and "auxiliar administrativo" in nombre_temario.lower()
        
        if es_aux_admin:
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
    - Para temas de Office 365 (Word, Excel, Access, Outlook):
    * Funciones de menús y barras de herramientas
    * Atajos de teclado comunes
    * Formatos de archivo
    * Operaciones básicas y frecuentes
    * NO preguntar por funciones muy avanzadas o poco usadas
    - Para Internet: navegadores, protocolos básicos, seguridad elemental
    """
        else:
            # Es TAI (Técnico Auxiliar de Informática)
            if nombre_bloque:
                if "organización" in nombre_bloque.lower() or "estado" in nombre_bloque.lower():
                    contexto_bloque = """
    CONTEXTO DEL BLOQUE (Organización del Estado / Administración):
    - Preguntas sobre derecho constitucional, administrativo y normativa española
    - Incluir preguntas sobre artículos específicos, plazos, composición de órganos
    - Usar terminología jurídica precisa
    - Preguntar por leyes concretas (Ley 39/2015, Ley 40/2015, EBEP, etc.)
    """
                elif "tecnología" in nombre_bloque.lower() or "básica" in nombre_bloque.lower():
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

        # Construir sección de ejemplos si hay
        ejemplos_texto = ""
        if ejemplos_reales and len(ejemplos_reales) > 0:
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

        prompt = f"""Eres un experto en preparación de oposiciones en España.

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

        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        contenido = response.choices[0].message.content.strip()
        
        # Limpiar si viene con markdown
        if contenido.startswith("```"):
            lineas = contenido.split("\n")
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

    def validar_pregunta(
        self, 
        pregunta: dict, 
        titulo_tema: str,
        nombre_bloque: str = None,
        nombre_temario: str = None,
        ejemplos_reales: list = None
    ) -> dict:
        """Valida una pregunta usando Anthropic."""

        # Detectar tipo de pregunta
        enunciado = pregunta.get("enunciado", "").lower()
        es_pregunta_incorrecta = "incorrecta" in enunciado or "no es" in enunciado or "no corresponde" in enunciado
        
        tipo_pregunta = "INCORRECTA" if es_pregunta_incorrecta else "CORRECTA"

        # Construir sección de ejemplos si hay
        ejemplos_texto = ""
        if ejemplos_reales and len(ejemplos_reales) > 0:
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

        # Contexto según temario y bloque
        contexto_bloque = ""
        es_aux_admin = nombre_temario and "auxiliar administrativo" in nombre_temario.lower()
        
        if es_aux_admin:
            contexto_bloque = """
    CONTEXTO DEL TEMARIO (Auxiliar Administrativo - Nivel C2):
    - Las preguntas deben ser directas y de dificultad media
    - No exigir detalles excesivamente técnicos
    - Enfoque práctico
    """
            if nombre_bloque and "ofimática" in nombre_bloque.lower():
                contexto_bloque += """
    CONTEXTO DEL BLOQUE (Actividad administrativa y ofimática):
    - Para Office 365: validar funciones comunes, no las muy avanzadas
    - Para atención al ciudadano: protocolos y derechos básicos
    - Para archivos: clasificación y ordenación estándar
    """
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
                elif "tecnología" in nombre_bloque.lower() or "básica" in nombre_bloque.lower():
                    contexto_bloque = """
    CONTEXTO DEL BLOQUE (Tecnología básica):
    - Preguntas sobre hardware, software, estructuras de datos y sistemas
    - Los datos técnicos deben ser precisos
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

        prompt = f"""Eres un revisor experto de preguntas de oposiciones en España.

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