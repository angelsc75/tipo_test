"""
Script para cargar el temario de Ayudantes de Museos 2025.

Ejecutar desde la raíz del proyecto:
python -m app.scripts.seed_ayudantes_museos
"""

import sys
sys.path.append(".")

from app.database import SessionLocal
from app.models.tema import Temario, Bloque, Tema


TEMARIO_MUSEOS = {
    "nombre": "Cuerpo de Ayudantes de Museos 2025",
    "descripcion": "Temario para las oposiciones del Cuerpo de Ayudantes de Museos",
    "bloques": [
        {
            "numero": 1,
            "nombre": "Legislación",
            "temas": [
                {
                    "numero": 1,
                    "titulo": "La Constitución Española de 1978. Características, estructura, elaboración y reforma. Principios constitucionales y valores superiores. Los derechos fundamentales y su especial protección."
                },
                {
                    "numero": 2,
                    "titulo": "Jefatura del Estado. Poderes legislativo, ejecutivo y judicial."
                },
                {
                    "numero": 3,
                    "titulo": "La Administración Pública: principios constitucionales. La organización territorial del Estado. La Administración General del Estado y su organización periférica. Las Comunidades Autónomas. Distribución competencial. Competencias en materia cultura, patrimonio y museos."
                },
                {
                    "numero": 4,
                    "titulo": "La Ley del Procedimiento Administrativo Común de las Administraciones Públicas. El Procedimiento administrativo común: concepto, naturaleza, caracteres y fases. Términos y plazos. Recursos administrativos."
                },
                {
                    "numero": 5,
                    "titulo": "Los actos jurídicos de la Administración: públicos y privados. El acto administrativo: concepto, elementos y clases. Eficacia y validez del acto administrativo. Nulidad y anulabilidad. La conversión, conservación y convalidación de los actos administrativos."
                },
                {
                    "numero": 6,
                    "titulo": "La Ley de Contratos del Sector Público. Concepto y tipos contractuales. Elementos de los contratos. Preparación de los contratos. Procedimiento de adjudicación. Efectos, cumplimiento y extinción."
                },
                {
                    "numero": 7,
                    "titulo": "Presupuestos Generales del Estado. Características y estructura. El ciclo presupuestario. Principales capítulos presupuestarios. Modificaciones presupuestarias."
                },
                {
                    "numero": 8,
                    "titulo": "Régimen jurídico del personal al servicio de las Administraciones Públicas. El Estatuto Básico del Empleado Público. Clases de personal al servicio de las Administraciones Públicas. Derechos y deberes. La ética pública."
                },
                {
                    "numero": 9,
                    "titulo": "La Unión Europea y sus tratados constitutivos. Sistema institucional. Fuentes del Derecho de la Unión y su trasposición al ordenamiento jurídico español."
                },
                {
                    "numero": 10,
                    "titulo": "La Ley 19/2013, de 9 de diciembre, de transparencia, acceso a la información pública y buen gobierno. El Consejo de Transparencia y Buen Gobierno: Funciones. El Gobierno Abierto. El Portal de Transparencia. Las Unidades de Información de Transparencia (UITS)."
                },
                {
                    "numero": 11,
                    "titulo": "Las políticas de igualdad y no discriminación: normativa vigente. Los derechos de las personas con discapacidad; protección a los colectivos más desfavorecidos; la dependencia. Políticas de igualdad de género. La lucha contra la violencia de género. Derechos de las personas LGTBI e igualdad de las personas trans."
                },
                {
                    "numero": 12,
                    "titulo": "La legislación estatal sobre patrimonio histórico. Acuerdos y tratados internacionales sobre protección del patrimonio histórico suscritos por España. Tratamiento del patrimonio histórico en la Unión Europea. Niveles de protección jurídica del patrimonio histórico. Su régimen jurídico. Regímenes especiales de protección."
                },
                {
                    "numero": 13,
                    "titulo": "Tráfico de bienes culturales: movilidad y traslado geográfico de los bienes culturales dentro del territorio nacional. Importación y exportación. Tráfico jurídico: transacciones y cambio de propiedades de los bienes culturales."
                },
                {
                    "numero": 14,
                    "titulo": "Tráfico ilícito de bienes culturales. Normativa y métodos operativos de protección. La labor de las Fuerzas y Cuerpos de Seguridad del Estado. Infracciones y sanciones administrativas. Protección penal del patrimonio histórico."
                },
                {
                    "numero": 15,
                    "titulo": "Modos de adquisición de bienes culturales por las Administraciones Públicas. Las medidas de fomento del patrimonio histórico español según la legislación vigente. El patrocinio y el mecenazgo: concepto, tipos y su incidencia en los museos. La garantía del Estado."
                },
                {
                    "numero": 16,
                    "titulo": "Normativa estatal en materia de museos. El Reglamento de Museos de Titularidad Estatal y del Sistema Español de Museos y otra normativa reguladora."
                }
            ]
        }
    ]
}


def cargar_temario_museos():
    db = SessionLocal()
    
    try:
        # Verificar si el temario ya existe
        temario_existente = db.query(Temario).filter(
            Temario.nombre == TEMARIO_MUSEOS["nombre"]
        ).first()
        
        if temario_existente:
            print(f"El temario '{TEMARIO_MUSEOS['nombre']}' ya existe (ID: {temario_existente.id})")
            print("Si quieres recargarlo, elimínalo primero de la base de datos.")
            return
        
        # Crear temario
        temario = Temario(
            nombre=TEMARIO_MUSEOS["nombre"],
            descripcion=TEMARIO_MUSEOS["descripcion"]
        )
        db.add(temario)
        db.flush()
        
        print(f"✓ Temario creado: {temario.nombre} (ID: {temario.id})")
        
        # Crear bloques y temas
        for bloque_data in TEMARIO_MUSEOS["bloques"]:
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
        print(f"RESUMEN TEMARIO AYUDANTES DE MUSEOS:")
        print(f"  Bloques: {len(TEMARIO_MUSEOS['bloques'])}")
        total_temas = sum(len(b['temas']) for b in TEMARIO_MUSEOS['bloques'])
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
    cargar_temario_museos()