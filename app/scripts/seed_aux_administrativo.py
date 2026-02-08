"""
Script para cargar el temario de Auxiliar Administrativo.

Ejecutar desde la raíz del proyecto:
python -m app.scripts.seed_auxiliar_administrativo
"""

import sys
sys.path.append(".")

from app.database import SessionLocal
from app.models.tema import Temario, Bloque, Tema


TEMARIO_AUX_ADMIN = {
    "nombre": "Auxiliar Administrativo del Estado",
    "descripcion": "Temario para las oposiciones de Auxiliar Administrativo de la Administración General del Estado",
    "bloques": [
        {
            "numero": 1,
            "nombre": "Organización pública",
            "temas": [
                {
                    "numero": 1,
                    "titulo": "La Constitución Española de 1978. Características. Los principios constitucionales y los valores superiores. Derechos y deberes fundamentales. Su garantía y suspensión."
                },
                {
                    "numero": 2,
                    "titulo": "El Tribunal Constitucional. La reforma de la Constitución. La Corona: funciones constitucionales del Rey. Sucesión y regencia."
                },
                {
                    "numero": 3,
                    "titulo": "Las Cortes Generales: composición, atribuciones y funcionamiento del Congreso de los Diputados y Senado. El Defensor del Pueblo."
                },
                {
                    "numero": 4,
                    "titulo": "El Poder Judicial. El Consejo General del Poder Judicial. El Tribunal Supremo. La organización judicial española."
                },
                {
                    "numero": 5,
                    "titulo": "El Gobierno y la Administración. El Presidente del Gobierno. El Consejo de Ministros. Designación, causas de cese y responsabilidad del Gobierno."
                },
                {
                    "numero": 6,
                    "titulo": "El Gobierno Abierto: concepto y principios informadores. La Agenda 2030 y los Objetivos de Desarrollo Sostenible."
                },
                {
                    "numero": 7,
                    "titulo": "La Ley 19/2013, de 9 de diciembre, de transparencia, acceso a la información pública y buen gobierno."
                },
                {
                    "numero": 8,
                    "titulo": "La Administración General del Estado. Órganos centrales. Órganos superiores y órganos directivos. Órganos territoriales. Otros órganos administrativos. La Administración del Estado en el exterior."
                },
                {
                    "numero": 9,
                    "titulo": "La Organización territorial del Estado. Las Comunidades Autónomas: Constitución y distribución de competencias entre el Estado y las Comunidades Autónomas. La Administración local: entidades que la integran. La provincia, el municipio y la isla."
                },
                {
                    "numero": 10,
                    "titulo": "La organización de la Unión Europea. El Consejo Europeo, el Consejo, el Parlamento Europeo, la Comisión Europea y el Tribunal de Justicia de la Unión Europea."
                },
                {
                    "numero": 11,
                    "titulo": "Las Leyes del Procedimiento Administrativo Común de las Administraciones Públicas y del Régimen Jurídico del Sector Público. El procedimiento administrativo común y sus fases. La revisión de los actos en vía administrativa: revisión de oficio y recursos administrativos. El recurso contencioso-administrativo. Actividad administrativa impugnable. Las partes: capacidad, legitimación, representación y defensa."
                },
                {
                    "numero": 12,
                    "titulo": "La protección de datos personales y su régimen jurídico: principios, derechos y obligaciones."
                },
                {
                    "numero": 13,
                    "titulo": "El personal funcionario al servicio de las Administraciones públicas: concepto y clases. Régimen jurídico. El Registro Central de Personal. Programación de efectivos y Oferta de Empleo Público. Selección. Provisión de puestos de trabajo. Situaciones administrativas de los funcionarios."
                },
                {
                    "numero": 14,
                    "titulo": "Derechos y deberes de los funcionarios. La carrera administrativa. Promoción interna. El sistema de retribuciones e indemnizaciones. Régimen disciplinario. El régimen de la Seguridad Social de los funcionarios."
                },
                {
                    "numero": 15,
                    "titulo": "El presupuesto del Estado en España. Contenido, elaboración y estructura. Fases del ciclo presupuestario."
                },
                {
                    "numero": 16,
                    "titulo": "Políticas de igualdad y contra la violencia de género. Políticas de igualdad de trato y no discriminación de las personas LGTBI. Discapacidad y dependencia: régimen jurídico."
                }
            ]
        },
        {
            "numero": 2,
            "nombre": "Actividad administrativa y ofimática",
            "temas": [
                {
                    "numero": 1,
                    "titulo": "Atención al público: acogida e información al ciudadano. Atención de personas con discapacidad."
                },
                {
                    "numero": 2,
                    "titulo": "Los servicios de información administrativa. Información general y particular al ciudadano. Iniciativas. Reclamaciones. Quejas. Peticiones."
                },
                {
                    "numero": 3,
                    "titulo": "Concepto de documento, registro y archivo. Funciones del registro y del archivo. Clases de archivo y criterios de ordenación."
                },
                {
                    "numero": 4,
                    "titulo": "Administración electrónica y servicios al ciudadano. La información administrativa. Análisis de principales páginas web de carácter público. Servicios telemáticos. Oficinas integradas de atención al ciudadano. Ventanilla única empresarial. El Punto de Acceso General de la Administración General del Estado."
                },
                {
                    "numero": 5,
                    "titulo": "Informática básica: conceptos fundamentales sobre el hardware y el software. Sistemas de almacenamiento de datos. Sistemas operativos. Nociones básicas de seguridad informática."
                },
                {
                    "numero": 6,
                    "titulo": "Introducción al sistema operativo: el entorno Windows. Fundamentos. Trabajo en el entorno gráfico de Windows: ventanas, iconos, menús contextuales, cuadros de diálogo. El escritorio y sus elementos. El menú inicio. Copilot."
                },
                {
                    "numero": 7,
                    "titulo": "El explorador de Windows. Gestión de carpetas y archivos. Operaciones de búsqueda. Herramientas «Este equipo» y «Acceso rápido». Accesorios. Herramientas del sistema."
                },
                {
                    "numero": 8,
                    "titulo": "Procesadores de texto: Word 365. Principales funciones y utilidades. Creación y estructuración del documento. Gestión, grabación, recuperación e impresión de ficheros. Personalización del entorno de trabajo."
                },
                {
                    "numero": 9,
                    "titulo": "Hojas de cálculo: Excel 365. Principales funciones y utilidades. Libros, hojas y celdas. Configuración. Introducción y edición de datos. Fórmulas y funciones. Gráficos. Gestión de datos. Personalización del entorno de trabajo."
                },
                {
                    "numero": 10,
                    "titulo": "Bases de datos: Access 365. Principales funciones y utilidades. Tablas. Consultas. Formularios. Informes. Relaciones. Importación, vinculación y exportación de datos."
                },
                {
                    "numero": 11,
                    "titulo": "Correo electrónico: Outlook 365. Conceptos elementales y funcionamiento. El entorno de trabajo. Enviar, recibir, responder y reenviar mensajes. Creación de mensajes. Reglas de mensaje. Libreta de direcciones."
                },
                {
                    "numero": 12,
                    "titulo": "La Red Internet: origen, evolución y estado actual. Conceptos elementales sobre protocolos y servicios en Internet. Funcionalidades básicas de los navegadores web."
                }
            ]
        }
    ]
}


def cargar_temario_auxiliar():
    db = SessionLocal()
    
    try:
        # Verificar si el temario ya existe
        temario_existente = db.query(Temario).filter(
            Temario.nombre == TEMARIO_AUX_ADMIN["nombre"]
        ).first()
        
        if temario_existente:
            print(f"El temario '{TEMARIO_AUX_ADMIN['nombre']}' ya existe (ID: {temario_existente.id})")
            print("Si quieres recargarlo, elimínalo primero de la base de datos.")
            return
        
        # Crear temario
        temario = Temario(
            nombre=TEMARIO_AUX_ADMIN["nombre"],
            descripcion=TEMARIO_AUX_ADMIN["descripcion"]
        )
        db.add(temario)
        db.flush()
        
        print(f"✓ Temario creado: {temario.nombre} (ID: {temario.id})")
        
        # Crear bloques y temas
        for bloque_data in TEMARIO_AUX_ADMIN["bloques"]:
            bloque = Bloque(
                temario_id=temario.id,
                numero=bloque_data["numero"],
                nombre=bloque_data["nombre"],
                orden=bloque_data["numero"]
            )
            db.add(bloque)
            db.flush()
            
            print(f"\n  ✓ Bloque {bloque.numero}: {bloque.nombre}")
            
            for tema_data in bloque_data["temas"]:
                tema = Tema(
                    bloque_id=bloque.id,
                    numero=tema_data["numero"],
                    titulo=tema_data["titulo"],
                    orden=tema_data["numero"]
                )
                db.add(tema)
                print(f"      - Tema {tema.numero}: {tema.titulo[:50]}...")
        
        db.commit()
        
        # Resumen
        print(f"\n{'='*60}")
        print(f"RESUMEN TEMARIO AUXILIAR ADMINISTRATIVO:")
        print(f"  Bloques: {len(TEMARIO_AUX_ADMIN['bloques'])}")
        total_temas = sum(len(b['temas']) for b in TEMARIO_AUX_ADMIN['bloques'])
        print(f"  Temas: {total_temas}")
        print(f"{'='*60}")
        
        # Resumen global
        total_temarios = db.query(Temario).count()
        total_bloques = db.query(Bloque).count()
        total_temas_global = db.query(Tema).count()
        print(f"\nRESUMEN GLOBAL:")
        print(f"  Temarios totales: {total_temarios}")
        print(f"  Bloques totales: {total_bloques}")
        print(f"  Temas totales: {total_temas_global}")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    cargar_temario_auxiliar()