import sys
sys.path.append(".")

from app.database import SessionLocal
from app.models.tema import Temario, Bloque, Tema

def cargar_datos():
    db = SessionLocal()
    
    try:
        # Crear temario
        temario = Temario(
            nombre="Auxiliar Técnico Informático 2005",
            descripcion="Temario completo para oposiciones Auxiliar Técnico Informático"
        )
        db.add(temario)
        db.commit()
        db.refresh(temario)
        print(f"Temario creado: {temario.nombre}")
        
        # Crear bloque I
        bloque = Bloque(
            temario_id=temario.id,
            numero=1,
            nombre="Organización del Estado y Administración electrónica",
            descripcion="Constitución, órganos del Estado y administración electrónica",
            orden=1
        )
        db.add(bloque)
        db.commit()
        db.refresh(bloque)
        print(f"Bloque creado: {bloque.nombre}")
        
        # Crear los 9 temas
        temas_data = [
            {
                "numero": 1,
                "titulo": "La Constitución Española de 1978. Derechos y deberes fundamentales. Su garantía y suspensión. La Corona: funciones constitucionales del Rey."
            },
            {
                "numero": 2,
                "titulo": "Las Cortes Generales: atribuciones del Congreso de los Diputados y del Senado. El Tribunal Constitucional: composición y atribuciones. El Defensor del Pueblo."
            },
            {
                "numero": 3,
                "titulo": "El Gobierno: composición, nombramiento y cese. Las funciones del Gobierno. Relaciones entre el Gobierno y las Cortes Generales."
            },
            {
                "numero": 4,
                "titulo": "El texto refundido del Estatuto Básico del Empleo Público y demás normativa de aplicación: derechos y deberes, formas de provisión de puestos, promoción interna y carrera profesional; situaciones administrativas, incompatibilidades y régimen sancionador. La Ley 19/2013, de 9 de diciembre, de transparencia, acceso a la información pública y buen gobierno. La Agenda 2030 y los Objetivos de Desarrollo Sostenible."
            },
            {
                "numero": 5,
                "titulo": "Políticas de igualdad y contra la violencia de género. Políticas de igualdad de trato y no discriminación de las personas LGTBI. Discapacidad y dependencia: régimen jurídico."
            },
            {
                "numero": 6,
                "titulo": "La sociedad de la información. Identidad y firma electrónica: régimen jurídico. El DNI electrónico. La Agenda Digital para España."
            },
            {
                "numero": 7,
                "titulo": "La protección de datos personales y su régimen jurídico: principios, derechos y obligaciones. Derechos digitales."
            },
            {
                "numero": 8,
                "titulo": "Acceso electrónico de los ciudadanos a los servicios públicos y normativa de desarrollo. La gestión electrónica de los procedimientos administrativos: registros, notificaciones y uso de medios electrónicos. Esquema Nacional de Seguridad y de Interoperabilidad. Normas técnicas de Interoperabilidad."
            },
            {
                "numero": 9,
                "titulo": "Instrumentos para el acceso electrónico a las Administraciones públicas: sedes electrónicas, canales y puntos de acceso, identificación y autenticación. Infraestructuras y servicios comunes en materia de administración electrónica."
            }
        ]
        
        for tema_data in temas_data:
            tema = Tema(
                bloque_id=bloque.id,
                numero=tema_data["numero"],
                titulo=tema_data["titulo"],
                orden=tema_data["numero"]
            )
            db.add(tema)
            print(f"Tema {tema_data['numero']} creado")
        
        db.commit()
        print("\n✓ Datos cargados correctamente")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    cargar_datos()
