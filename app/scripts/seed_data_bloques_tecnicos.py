"""
Script para cargar los bloques II, III y IV con sus temas.

Ejecutar desde la raíz del proyecto:
python -m app.scripts.seed_bloques_tecnicos
"""

import sys
sys.path.append(".")

from app.database import SessionLocal
from app.models.tema import Temario, Bloque, Tema


BLOQUES_TEMAS = [
    {
        "numero": 2,
        "nombre": "Tecnología básica",
        "temas": [
            {
                "numero": 1,
                "titulo": "Informática básica. Representación y comunicación de la información: elementos constitutivos de un sistema de información. Características y funciones. Arquitectura de ordenadores. Componentes internos de los equipos microinformáticos."
            },
            {
                "numero": 2,
                "titulo": "Periféricos: conectividad y administración. Elementos de impresión. Elementos de almacenamiento. Elementos de visualización y digitalización."
            },
            {
                "numero": 3,
                "titulo": "Tipos abstractos y Estructuras de datos. Organizaciones de ficheros. Algoritmos. Formatos de información y ficheros."
            },
            {
                "numero": 4,
                "titulo": "Sistemas operativos. Características y elementos constitutivos. Sistemas Windows. Sistemas Unix y Linux. Sistemas operativos para dispositivos móviles."
            },
            {
                "numero": 5,
                "titulo": "Sistemas de gestión de bases de datos relacionales, orientados a objetos y NoSQL: características y componentes."
            }
        ]
    },
    {
        "numero": 3,
        "nombre": "Desarrollo de sistemas",
        "temas": [
            {
                "numero": 1,
                "titulo": "Modelado de datos, metodologías y reglas. Entidades, atributos y relaciones. Diseño de bases de datos. Diseño lógico y físico. El modelo lógico relacional. Normalización."
            },
            {
                "numero": 2,
                "titulo": "Lenguajes de programación. Representación de tipos de datos. Operadores. Instrucciones condicionales. Bucles y recursividad. Procedimientos, funciones y parámetros. Vectores y registros. Estructura de un programa."
            },
            {
                "numero": 3,
                "titulo": "Lenguajes de interrogación de bases de datos. Estándar ANSI SQL. Procedimientos almacenados. Eventos y disparadores."
            },
            {
                "numero": 4,
                "titulo": "Diseño y programación orientada a objetos. Elementos y componentes software: objetos, clases, herencia, métodos, sobrecarga. Ventajas e inconvenientes. Patrones de diseño y lenguaje de modelado unificado (UML)."
            },
            {
                "numero": 5,
                "titulo": "Arquitectura Java EE/Jakarta EE y plataforma .NET: componentes, persistencia y seguridad. Características, elementos, lenguajes y funciones en ambos entornos. Desarrollo de interfaces."
            },
            {
                "numero": 6,
                "titulo": "Arquitectura de sistemas cliente/servidor y multicapas: componentes y operación. Arquitecturas de servicios web y protocolos asociados."
            },
            {
                "numero": 7,
                "titulo": "Aplicaciones web. Desarrollo web front-end y en servidor, multiplataforma y multidispositivo. Lenguajes: HTML, XML y sus derivaciones. Navegadores y lenguajes de programación web. Lenguajes de script."
            },
            {
                "numero": 8,
                "titulo": "Accesibilidad, diseño universal y usabilidad. Acceso y usabilidad de las tecnologías, productos y servicios relacionados con la sociedad de la información. Confidencialidad y disponibilidad de la información en puestos de usuario final. Conceptos de seguridad en el desarrollo de los sistemas."
            },
            {
                "numero": 9,
                "titulo": "Repositorios: estructura y actualización. Generación de código y documentación. Metodologías de desarrollo. Pruebas. Programas para control de versiones. Plataformas de desarrollo colaborativo de software."
            }
        ]
    },
    {
        "numero": 4,
        "nombre": "Sistemas y comunicaciones",
        "temas": [
            {
                "numero": 1,
                "titulo": "Administración del Sistema operativo y software de base. Actualización, mantenimiento y reparación del sistema operativo."
            },
            {
                "numero": 2,
                "titulo": "Administración de bases de datos. Sistemas de almacenamiento y su virtualización. Políticas, sistemas y procedimientos de backup y su recuperación. Backup de sistemas físicos y virtuales. Virtualización de sistemas y virtualización de puestos de usuario."
            },
            {
                "numero": 3,
                "titulo": "Administración de servidores de correo electrónico y sus protocolos. Administración de contenedores y microservicios."
            },
            {
                "numero": 4,
                "titulo": "Administración de redes de área local. Gestión de usuarios. Gestión de dispositivos. Monitorización y control de tráfico."
            },
            {
                "numero": 5,
                "titulo": "Conceptos de seguridad de los sistemas de información. Seguridad física. Seguridad lógica. Amenazas y vulnerabilidades. Técnicas criptográficas y protocolos seguros. Mecanismos de firma digital. Infraestructura física de un CPD: acondicionamiento y equipamiento. Sistemas de gestión de incidencias. Control remoto de puestos de usuario."
            },
            {
                "numero": 6,
                "titulo": "Comunicaciones. Medios de transmisión. Modos de comunicación. Equipos terminales y equipos de interconexión y conmutación. Redes de comunicaciones. Redes de conmutación y redes de difusión. Comunicaciones móviles e inalámbricas."
            },
            {
                "numero": 7,
                "titulo": "El modelo TCP/IP y el modelo de referencia de interconexión de sistemas abiertos (OSI) de ISO. Protocolos TCP/IP."
            },
            {
                "numero": 8,
                "titulo": "Internet: arquitectura de red. Origen, evolución y estado actual. Principales servicios. Protocolos HTTP, HTTPS y SSL/TLS."
            },
            {
                "numero": 9,
                "titulo": "Seguridad y protección en redes de comunicaciones. Seguridad perimetral. Acceso remoto seguro a redes. Redes privadas virtuales (VPN). Seguridad en el puesto del usuario."
            },
            {
                "numero": 10,
                "titulo": "Redes locales. Tipología. Técnicas de transmisión. Métodos de acceso. Dispositivos de interconexión."
            }
        ]
    }
]


def cargar_bloques_tecnicos():
    db = SessionLocal()
    
    try:
        # Obtener el temario existente (TAI)
        temario = db.query(Temario).first()
        
        if not temario:
            print("Error: No hay temario. Ejecuta primero seed_data.py")
            return
        
        print(f"Temario encontrado: {temario.nombre} (ID: {temario.id})")
        
        for bloque_data in BLOQUES_TEMAS:
            # Verificar si el bloque ya existe
            bloque_existente = db.query(Bloque).filter(
                Bloque.temario_id == temario.id,
                Bloque.numero == bloque_data["numero"]
            ).first()
            
            if bloque_existente:
                print(f"Bloque {bloque_data['numero']} ya existe, saltando...")
                continue
            
            # Crear bloque
            bloque = Bloque(
                temario_id=temario.id,
                numero=bloque_data["numero"],
                nombre=bloque_data["nombre"],
                orden=bloque_data["numero"]
            )
            db.add(bloque)
            db.flush()  # Para obtener el ID
            
            print(f"\n✓ Bloque {bloque.numero}: {bloque.nombre}")
            
            # Crear temas del bloque
            for tema_data in bloque_data["temas"]:
                tema = Tema(
                    bloque_id=bloque.id,
                    numero=tema_data["numero"],
                    titulo=tema_data["titulo"],
                    orden=tema_data["numero"]
                )
                db.add(tema)
                print(f"  - Tema {tema.numero}: {tema.titulo[:60]}...")
        
        db.commit()
        
        # Resumen
        total_bloques = db.query(Bloque).count()
        total_temas = db.query(Tema).count()
        print(f"\n{'='*50}")
        print(f"RESUMEN:")
        print(f"  Bloques totales: {total_bloques}")
        print(f"  Temas totales: {total_temas}")
        print(f"{'='*50}")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    cargar_bloques_tecnicos()