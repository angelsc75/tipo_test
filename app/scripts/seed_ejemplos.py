"""
Script para cargar preguntas de ejemplo de exámenes reales.
Estas preguntas se usarán como referencia para que el LLM genere nuevas preguntas
con el mismo estilo y dificultad.

Ejecutar desde la raíz del proyecto:
python -m app.scripts.seed_ejemplos
"""

import sys
sys.path.append(".")

from app.database import SessionLocal
from app.models.tema import Tema
from app.models.pregunta import Pregunta

# Preguntas de ejemplo del examen TAI 2024 - Bloque I
# Solo preguntas 1-18 que corresponden a los temas del Bloque I

PREGUNTAS_EJEMPLO = [
    # Tema 1: Constitución Española - Derechos y deberes, Corona
    {
        "tema_num": 1,
        "pregunta": {
            "enunciado": "¿Cuál de los siguientes derechos recogidos en el Capítulo Segundo del Título I de la Constitución Española NO forma parte de los Derechos Fundamentales y Libertades Públicas (Artículos 15 a 29)?",
            "opciones": [
                {"texto": "Derecho a sindicarse libremente.", "correcta": False},
                {"texto": "Derecho a la propiedad privada.", "correcta": True},
                {"texto": "Derecho a la producción y creación literaria, artística, científica y técnica.", "correcta": False},
                {"texto": "Derecho a elegir libremente su residencia.", "correcta": False}
            ],
            "explicacion": "El derecho a la propiedad privada está recogido en el artículo 33, fuera de la sección de Derechos Fundamentales (arts. 15-29).",
            "fuente": "Examen TAI 2024 - Pregunta 1"
        }
    },
    {
        "tema_num": 1,
        "pregunta": {
            "enunciado": "Según el Título I, Capítulo Cuarto, \"De las garantías de las libertades y derechos fundamentales\" de la Constitución Española de 1978, señale la opción correcta:",
            "opciones": [
                {"texto": "Los derechos y libertades reconocidos no vinculan a todas las Administraciones Públicas.", "correcta": False},
                {"texto": "Sólo por ley orgánica podrá regularse el ejercicio de tales derechos y libertades.", "correcta": False},
                {"texto": "Una ley orgánica regulará la institución del Defensor del Pueblo.", "correcta": True},
                {"texto": "El reconocimiento, el respeto y la protección de los principios reconocidos en el Capítulo tercero, informará la judicialización positiva, la práctica legislativa y la actuación de los poderes públicos.", "correcta": False}
            ],
            "explicacion": "Según el artículo 54 CE, una ley orgánica regulará la institución del Defensor del Pueblo.",
            "fuente": "Examen TAI 2024 - Pregunta 2"
        }
    },
    {
        "tema_num": 1,
        "pregunta": {
            "enunciado": "Señale la respuesta INCORRECTA de acuerdo con el Título II, artículo 62 de la Constitución Española de 1978. Corresponde al Rey:",
            "opciones": [
                {"texto": "Convocar a referéndum en los casos previstos en la Constitución, previa autorización de las Cortes Generales.", "correcta": True},
                {"texto": "Convocar y disolver las Cortes Generales y convocar elecciones en los términos previstos en la Constitución.", "correcta": False},
                {"texto": "Proponer el candidato a Presidente de Gobierno y, en su caso, nombrarlo, así como poner fin a sus funciones en los términos previstos en la Constitución.", "correcta": False},
                {"texto": "Nombrar y separar a los miembros del Gobierno, a propuesta de su Presidente.", "correcta": False}
            ],
            "explicacion": "El Rey convoca a referéndum a propuesta del Presidente del Gobierno, no previa autorización de las Cortes.",
            "fuente": "Examen TAI 2024 - Pregunta 3"
        }
    },
    # Tema 2: Cortes Generales, Tribunal Constitucional, Defensor del Pueblo
    {
        "tema_num": 2,
        "pregunta": {
            "enunciado": "¿Quién puede ser elegido Defensor del Pueblo, según la Ley Orgánica 3/1981, de 6 de abril?",
            "opciones": [
                {"texto": "Cualquier Magistrado elegido por las Cortes Generales.", "correcta": False},
                {"texto": "Cualquier Senador elegido por las Cortes Generales.", "correcta": False},
                {"texto": "Cualquier persona que se encuentre en el pleno disfrute de sus derechos civiles.", "correcta": False},
                {"texto": "Cualquier español mayor de edad que se encuentre en el pleno disfrute de sus derechos civiles y políticos.", "correcta": True}
            ],
            "explicacion": "Según la LO 3/1981, puede ser elegido Defensor del Pueblo cualquier español mayor de edad en pleno disfrute de sus derechos civiles y políticos.",
            "fuente": "Examen TAI 2024 - Pregunta 4"
        }
    },
    {
        "tema_num": 2,
        "pregunta": {
            "enunciado": "Según el artículo 71 de la Constitución Española de 1978, ¿quién es el competente en las causas contra Diputados y Senadores?",
            "opciones": [
                {"texto": "Sala de lo Penal del Tribunal Constitucional.", "correcta": False},
                {"texto": "Sala de lo Contencioso Administrativo del Tribunal Supremo.", "correcta": False},
                {"texto": "Sala de lo Penal del Tribunal Supremo.", "correcta": True},
                {"texto": "Sala de lo Civil del Tribunal Supremo.", "correcta": False}
            ],
            "explicacion": "Según el artículo 71.3 CE, en las causas contra Diputados y Senadores será competente la Sala de lo Penal del Tribunal Supremo.",
            "fuente": "Examen TAI 2024 - Pregunta 5"
        }
    },
    {
        "tema_num": 2,
        "pregunta": {
            "enunciado": "Según el Título III \"De las Cortes Generales\" de la Constitución Española de 1978, las Cámaras podrán:",
            "opciones": [
                {"texto": "Recibir peticiones individuales y colectivas, siempre por escrito, quedando prohibida la presentación directa por manifestaciones ciudadanas.", "correcta": True},
                {"texto": "Delegar en las Comisiones Legislativas Permanentes la aprobación de proyectos o proposiciones de ley relativas a los Presupuestos Generales del Estado.", "correcta": False},
                {"texto": "Reunirse en sesión extraordinaria a petición de la mayoría simple de los miembros de cualquiera de las Cámaras.", "correcta": False},
                {"texto": "Nombrar conjuntamente Comisiones de Investigación sobre asuntos de interés público. Sus conclusiones serán vinculantes para los Tribunales.", "correcta": False}
            ],
            "explicacion": "Según el artículo 77 CE, las Cámaras pueden recibir peticiones individuales y colectivas, siempre por escrito, quedando prohibida la presentación directa por manifestaciones ciudadanas.",
            "fuente": "Examen TAI 2024 - Pregunta 6"
        }
    },
    {
        "tema_num": 2,
        "pregunta": {
            "enunciado": "Según lo establecido en el artículo 159 de la Constitución Española de 1978, los miembros del Tribunal Constitucional serán designados por períodos de:",
            "opciones": [
                {"texto": "9 años y se renovarán por terceras partes cada 3.", "correcta": True},
                {"texto": "9 años y se renovarán por terceras partes cada 2.", "correcta": False},
                {"texto": "6 años y se renovarán por terceras partes cada 3.", "correcta": False},
                {"texto": "6 años y se renovarán por terceras partes cada 2.", "correcta": False}
            ],
            "explicacion": "Según el artículo 159.3 CE, los miembros del TC son designados por 9 años y se renuevan por terceras partes cada 3 años.",
            "fuente": "Examen TAI 2024 - Pregunta 7"
        }
    },
    # Tema 3: El Gobierno
    {
        "tema_num": 3,
        "pregunta": {
            "enunciado": "El Gobierno se rige, en su organización y funcionamiento, entre otras, por la Ley:",
            "opciones": [
                {"texto": "Ley 50/1997, de 27 de noviembre.", "correcta": True},
                {"texto": "Ley 50/1999, de 26 de noviembre.", "correcta": False},
                {"texto": "Ley 50/1996, de 28 de noviembre.", "correcta": False},
                {"texto": "Ley 50/1998, de 29 de noviembre.", "correcta": False}
            ],
            "explicacion": "La Ley 50/1997, de 27 de noviembre, del Gobierno, regula su organización y funcionamiento.",
            "fuente": "Examen TAI 2024 - Pregunta 8"
        }
    },
    {
        "tema_num": 3,
        "pregunta": {
            "enunciado": "La Constitución Española de 1978 en su artículo 113 establece que:",
            "opciones": [
                {"texto": "El Congreso de los Diputados puede exigir la responsabilidad jurídica del Gobierno mediante la adopción por mayoría absoluta de la moción de censura.", "correcta": False},
                {"texto": "El Congreso de los Diputados puede exigir la responsabilidad política del Gobierno mediante la adopción por mayoría simple de la moción de censura.", "correcta": False},
                {"texto": "El Congreso de los Diputados puede exigir la responsabilidad civil del Gobierno mediante la adopción por mayoría absoluta de la moción de censura.", "correcta": False},
                {"texto": "El Congreso de los Diputados puede exigir la responsabilidad política del Gobierno mediante la adopción por mayoría absoluta de la moción de censura.", "correcta": True}
            ],
            "explicacion": "Según el artículo 113 CE, el Congreso puede exigir la responsabilidad política del Gobierno mediante moción de censura adoptada por mayoría absoluta.",
            "fuente": "Examen TAI 2024 - Pregunta 9"
        }
    },
    # Tema 4: EBEP, Transparencia, Agenda 2030
    {
        "tema_num": 4,
        "pregunta": {
            "enunciado": "Señale la respuesta correcta sobre la solicitud de acceso a la información pública que recoge el artículo 17 de la Ley 19/2013, de 9 de diciembre, de transparencia, acceso a la información pública y buen gobierno:",
            "opciones": [
                {"texto": "Sólo se podrá presentar en castellano.", "correcta": False},
                {"texto": "Es obligatorio indicar una dirección de contacto electrónica, a efectos de comunicaciones.", "correcta": False},
                {"texto": "Deberá dirigirse al titular del órgano administrativo o entidad que posea la información.", "correcta": True},
                {"texto": "Deberá motivarse.", "correcta": False}
            ],
            "explicacion": "Según el artículo 17 de la Ley 19/2013, la solicitud deberá dirigirse al titular del órgano administrativo o entidad que posea la información.",
            "fuente": "Examen TAI 2024 - Pregunta 12"
        }
    },
    # Tema 6: Sociedad de la información, firma electrónica, DNI-e
    {
        "tema_num": 6,
        "pregunta": {
            "enunciado": "Tal y como se recoge en la Resolución de 14 de diciembre de 2015, de la Dirección de Tecnologías de la Información y las Comunicaciones, por la que se establecen las prescripciones técnicas necesarias para el desarrollo y aplicación del sistema Cl@ve, señale la respuesta correcta:",
            "opciones": [
                {"texto": "Es un sistema que está dirigido a los ciudadanos que cumplan con los requisitos indicados en las Prescripciones Técnicas.", "correcta": False},
                {"texto": "Ofrece tres niveles de garantía de registro asociados a la forma y a las garantías que ofrezca la comunicación de la información de registro por parte del ciudadano.", "correcta": False},
                {"texto": "Proporcionará a los usuarios tres modalidades de identificación electrónica basadas en el uso de claves concertadas.", "correcta": False},
                {"texto": "Permitirá también el acceso a servicios de firma electrónica, en particular, a servicios de firma de documentos electrónicos mediante certificados electrónicos centralizados.", "correcta": True}
            ],
            "explicacion": "El sistema Cl@ve permite el acceso a servicios de firma electrónica mediante certificados electrónicos centralizados.",
            "fuente": "Examen TAI 2024 - Pregunta 11"
        }
    },
    {
        "tema_num": 6,
        "pregunta": {
            "enunciado": "Indique la respuesta correcta sobre la vigencia que tienen los certificados electrónicos reconocidos incorporados al documento nacional de identidad, según la legislación vigente:",
            "opciones": [
                {"texto": "No podrá ser superior a tres años.", "correcta": False},
                {"texto": "No podrá ser superior a cuatro años.", "correcta": False},
                {"texto": "No podrá ser superior a cinco años.", "correcta": True},
                {"texto": "No podrá ser superior a seis años.", "correcta": False}
            ],
            "explicacion": "La vigencia de los certificados electrónicos del DNI-e no podrá ser superior a cinco años.",
            "fuente": "Examen TAI 2024 - Pregunta 13"
        }
    },
    {
        "tema_num": 6,
        "pregunta": {
            "enunciado": "La Ley 56/2007, de 28 de diciembre, de Medidas de Impulso de la Sociedad de la Información, ¿qué establece sobre la factura electrónica en el artículo 1?",
            "opciones": [
                {"texto": "Los formatos estructurados de las facturas electrónicas permitirán su visualización y emisión en las distintas lenguas oficiales existentes y en inglés, con la finalidad de garantizar los derechos de los usuarios nacionales y extranjeros.", "correcta": False},
                {"texto": "Los formatos estructurados de las facturas electrónicas permitirán su visualización y emisión en las distintas lenguas oficiales existentes, con la finalidad de garantizar los derechos de los usuarios.", "correcta": True},
                {"texto": "No trata en ningún artículo sobre la factura electrónica.", "correcta": False},
                {"texto": "La factura electrónica solo se utilizará en contratación, estando excluida de la justificación de ayudas y subvenciones.", "correcta": False}
            ],
            "explicacion": "Según la Ley 56/2007, los formatos de facturas electrónicas permitirán su visualización en las distintas lenguas oficiales existentes.",
            "fuente": "Examen TAI 2024 - Pregunta 14"
        }
    },
    # Tema 7: Protección de datos
    {
        "tema_num": 7,
        "pregunta": {
            "enunciado": "¿Qué principio relativo al tratamiento de datos personales definido en el Reglamento (UE) 2016/679 del Parlamento Europeo y del Consejo, de 27 de abril de 2016, se refiere a que los datos serán adecuados, pertinentes y limitados a lo necesario en relación con los fines para los que son tratados?",
            "opciones": [
                {"texto": "Limitación de la finalidad.", "correcta": False},
                {"texto": "Exactitud.", "correcta": False},
                {"texto": "Minimización de datos.", "correcta": True},
                {"texto": "Adecuación de datos.", "correcta": False}
            ],
            "explicacion": "El principio de minimización de datos establece que los datos deben ser adecuados, pertinentes y limitados a lo necesario.",
            "fuente": "Examen TAI 2024 - Pregunta 15"
        }
    },
    # Tema 8: Acceso electrónico, notificaciones, ENS, ENI
    {
        "tema_num": 8,
        "pregunta": {
            "enunciado": "Señale la respuesta INCORRECTA sobre el uso obligatorio de firma requerida a los interesados por parte de las Administraciones Públicas que recoge el artículo 11 de Ley 39/2015, de 1 de octubre, del Procedimiento Administrativo Común de las Administraciones Públicas:",
            "opciones": [
                {"texto": "Conocer el estado de la tramitación.", "correcta": True},
                {"texto": "Desistir de acciones.", "correcta": False},
                {"texto": "Presentar declaraciones responsables o comunicaciones.", "correcta": False},
                {"texto": "Formular solicitudes.", "correcta": False}
            ],
            "explicacion": "Conocer el estado de la tramitación no requiere firma, solo identificación.",
            "fuente": "Examen TAI 2024 - Pregunta 10"
        }
    },
    {
        "tema_num": 8,
        "pregunta": {
            "enunciado": "Señale la respuesta correcta respecto a las notificaciones según la Ley 39/2015, de 1 de octubre, del Procedimiento Administrativo Común de las Administraciones Públicas:",
            "opciones": [
                {"texto": "Toda notificación deberá ser cursada dentro del plazo de quince días a partir de la fecha en que el acto haya sido dictado.", "correcta": False},
                {"texto": "Cuando los interesados en un procedimiento sean desconocidos, se ignore el lugar de la notificación o bien, intentada ésta, no se hubiese podido practicar, la notificación se hará por medio de un anuncio publicado en el BOE.", "correcta": True},
                {"texto": "Las notificaciones se practicarán preferentemente en papel y, en todo caso, cuando el interesado resulte obligado a recibirlas por esta vía.", "correcta": False},
                {"texto": "Cuando la notificación se practique en el domicilio del interesado, de no hallarse presente éste en el momento de entregarse la notificación, podrá hacerse cargo de ella cualquier persona mayor de dieciséis años que se encuentre en el domicilio y haga constar su identidad.", "correcta": False}
            ],
            "explicacion": "Según la Ley 39/2015, cuando no se pueda practicar la notificación, se hará mediante anuncio en el BOE.",
            "fuente": "Examen TAI 2024 - Pregunta 16"
        }
    },
    # Tema 9: Sedes electrónicas, puntos de acceso
    {
        "tema_num": 9,
        "pregunta": {
            "enunciado": "De acuerdo con el Real Decreto 203/2021, de 30 de marzo, por el que se aprueba el Reglamento de actuación y funcionamiento del sector público por medios electrónicos, ¿cuál de las siguientes opciones forma parte del contenido mínimo que debe contener una sede electrónica?",
            "opciones": [
                {"texto": "Relación de los canales de acceso electrónico a dicha sede como instrumento de comunicación para los ciudadanos.", "correcta": False},
                {"texto": "Relación de los Puntos de Acceso General electrónicos que la referencian directa o indirectamente.", "correcta": False},
                {"texto": "Normativa reguladora del Registro al que se acceda a través de la sede electrónica.", "correcta": True},
                {"texto": "Enlace directo al Boletín Oficial correspondiente.", "correcta": False}
            ],
            "explicacion": "El contenido mínimo de una sede electrónica incluye la normativa reguladora del Registro al que se acceda.",
            "fuente": "Examen TAI 2024 - Pregunta 17"
        }
    },
    {
        "tema_num": 9,
        "pregunta": {
            "enunciado": "Marque la respuesta correcta relacionada con el nodo eIDAS español:",
            "opciones": [
                {"texto": "Para las Administraciones Públicas, la integración con el nodo eIDAS español se realiza a través de @Firma.", "correcta": False},
                {"texto": "Permite el reconocimiento de identidades en soportes físicos emitidas por otros países.", "correcta": False},
                {"texto": "Facilita la aceptación del DNI electrónico en servicios de Administración Electrónica de otras administraciones integrantes de la OCDE.", "correcta": False},
                {"texto": "Utiliza un sistema de intercambio de mensajes conforme al estándar SAML 2.0.", "correcta": True}
            ],
            "explicacion": "El nodo eIDAS español utiliza el estándar SAML 2.0 para el intercambio de mensajes.",
            "fuente": "Examen TAI 2024 - Pregunta 18"
        }
    }
]


def cargar_ejemplos():
    db = SessionLocal()
    
    try:
        # Obtener los temas del bloque I
        temas = db.query(Tema).all()
        temas_dict = {t.numero: t.id for t in temas}
        
        if not temas_dict:
            print("Error: No hay temas cargados. Ejecuta primero seed_data.py")
            return
        
        print(f"Temas encontrados: {temas_dict}")
        
        # Cargar preguntas de ejemplo
        contador = 0
        for ejemplo in PREGUNTAS_EJEMPLO:
            tema_num = ejemplo["tema_num"]
            
            if tema_num not in temas_dict:
                print(f"Advertencia: Tema {tema_num} no encontrado, saltando pregunta")
                continue
            
            tema_id = temas_dict[tema_num]
            
            # Añadir metadata de ejemplo
            contenido = ejemplo["pregunta"].copy()
            contenido["es_ejemplo"] = True
            contenido["dificultad"] = "media"
            
            pregunta = Pregunta(
                tema_id=tema_id,
                contenido=contenido,
                activa=True
            )
            
            db.add(pregunta)
            contador += 1
            print(f"Pregunta ejemplo cargada: Tema {tema_num} - {contenido['enunciado'][:50]}...")
        
        db.commit()
        print(f"\n✓ {contador} preguntas de ejemplo cargadas correctamente")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    cargar_ejemplos()