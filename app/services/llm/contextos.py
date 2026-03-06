"""Contextos centralizados para los servicios de LLM."""

from typing import Optional


def obtener_contexto(
    nombre_temario: str,
    nombre_bloque: str,
    tipo: str = "general"
) -> str:
    """
    Obtiene el contexto según temario y bloque.
    
    Args:
        nombre_temario: Nombre del temario
        nombre_bloque: Nombre del bloque
        tipo: "conceptos", "generador" o "validador"
    
    Returns:
        Contexto formateado como string
    """
    
    # Detectar tipo de temario
    temario_lower = (nombre_temario or "").lower()
    bloque_lower = (nombre_bloque or "").lower()
    
    if "museos" in temario_lower:
        return _contexto_museos(bloque_lower, tipo)
    elif "auxiliar administrativo" in temario_lower:
        return _contexto_auxiliar_administrativo(bloque_lower, tipo)
    elif "técnico" in temario_lower or "informatico" in temario_lower:
        return _contexto_tai(bloque_lower, tipo)
    
    return ""


def _contexto_museos(bloque_lower: str, tipo: str) -> str:
    """Contexto para Cuerpo de Ayudantes de Museos."""
    
    contexto_base = """
CONTEXTO DEL TEMARIO (Cuerpo de Ayudantes de Museos - Nivel C1):
- Las preguntas deben contextualizarse en el ámbito de museos y patrimonio cultural
- Nivel técnico, similar a otras oposiciones C1
- Combinar conocimientos generales de administración con especialización cultural
"""
    
    if "legislación" in bloque_lower:
        contexto_bloque = """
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
    else:
        contexto_bloque = ""
    
    return contexto_base + contexto_bloque


def _contexto_auxiliar_administrativo(bloque_lower: str, tipo: str) -> str:
    """Contexto para Auxiliar Administrativo del Estado."""
    
    contexto_base = """
CONTEXTO DEL TEMARIO (Auxiliar Administrativo del Estado - Nivel C2):
- Oposiciones de nivel C2 (grupo más básico)
- Preguntas más directas y menos técnicas
- Enfoque práctico en procedimientos administrativos y ofimática
"""
    
    if "organización" in bloque_lower:
        contexto_bloque = """
CONTEXTO DEL BLOQUE (Organización pública):
- Preguntas sobre Constitución, instituciones, procedimiento administrativo
- Incluir artículos y plazos pero sin excesivo detalle técnico
- Enfoque en lo más preguntado en exámenes: plazos, composición órganos, competencias
- "Derechos fundamentales" = arts. 15-29 CE
- "Derechos de los ciudadanos" = arts. 30-38 CE
"""
    elif "ofimática" in bloque_lower or "actividad" in bloque_lower:
        contexto_bloque = """
CONTEXTO DEL BLOQUE (Actividad administrativa y ofimática):
- Para temas de atención al ciudadano: protocolos, derechos, accesibilidad
- Para temas de archivo y documentos: tipos, clasificación, conservación
- Para temas de Microsoft 365 (Word, Excel, Access, Outlook):
  * Funciones de menús y barras de herramientas
  * Atajos de teclado comunes
  * Formatos de archivo
  * Operaciones básicas y frecuentes
  * NO preguntar por funciones muy avanzadas o poco usadas
- La versión de Windows es la 11 y la de Microsoft 365 es la de escritorio
- Para Internet: navegadores, protocolos básicos, seguridad elemental
"""
    else:
        contexto_bloque = ""
    
    return contexto_base + contexto_bloque


def _contexto_tai(bloque_lower: str, tipo: str) -> str:
    """Contexto para Técnico Auxiliar de Informática."""
    
    contexto_base = """
CONTEXTO DEL TEMARIO (Técnico Auxiliar de Informática - Nivel C1):
- Oposiciones de nivel C1 (técnico)
- Preguntas técnicas y detalladas
- Requiere conocimiento profundo de tecnología y normativa
"""
    
    if "organización" in bloque_lower or "estado" in bloque_lower:
        contexto_bloque = """
CONTEXTO DEL BLOQUE (Organización del Estado y Administración electrónica):
- Preguntas sobre derecho constitucional, administrativo y normativa española
- Incluir artículos específicos, plazos, composición de órganos
- "Derechos fundamentales" = arts. 15-29 CE (Sección 1ª del Capítulo II)
- "Derechos de los ciudadanos" = arts. 30-38 CE (Sección 2ª)
- "Principios rectores" = arts. 39-52 CE (Capítulo III)
- Incluir normativa de administración electrónica (Ley 39/2015, Ley 40/2015, ENS, ENI)
"""
    elif "tecnología básica" in bloque_lower:
        contexto_bloque = """
CONTEXTO DEL BLOQUE (Tecnología básica):
- Preguntas sobre hardware, software, estructuras de datos y sistemas
- Incluir preguntas sobre arquitecturas, componentes, formatos, estándares
- Los datos técnicos (capacidades, velocidades) deben ser precisos y actuales
- Preguntar por siglas y su significado (RAM, SSD, RAID, etc.)
"""
    elif "desarrollo" in bloque_lower:
        contexto_bloque = """
CONTEXTO DEL BLOQUE (Desarrollo de sistemas):
- Preguntas sobre programación, bases de datos, arquitecturas de software
- Incluir preguntas sobre SQL, patrones de diseño, UML, Java EE/.NET, desarrollo web
- El código y sintaxis en las opciones deben ser correctos
- Preguntar por conceptos de POO, normalización, metodologías ágiles
"""
    elif "sistemas" in bloque_lower and "comunicaciones" in bloque_lower:
        contexto_bloque = """
CONTEXTO DEL BLOQUE (Sistemas y comunicaciones):
- Preguntas sobre administración de sistemas, redes y seguridad
- Incluir preguntas sobre TCP/IP, modelo OSI, protocolos, puertos, comandos
- Los puertos estándar y configuraciones deben ser correctos
- Preguntar por seguridad, cifrado, VPN, firewalls
"""
    else:
        contexto_bloque = ""
    
    return contexto_base + contexto_bloque