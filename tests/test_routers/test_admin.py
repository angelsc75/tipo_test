"""Tests para el router de administración."""

import pytest


class TestAdminRouter:
    """Tests para /admin endpoints."""
    
    def test_listar_preguntas_pendientes(self, client):
        """Debe listar preguntas pendientes."""
        response = client.get("/admin/preguntas/pendientes")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_filtrar_preguntas(self, client, preguntas):
        """Debe filtrar preguntas."""
        response = client.get("/admin/preguntas/filtrar?estado=aprobada")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_filtrar_preguntas_por_temario(self, client, temario, preguntas):
        """Debe filtrar preguntas por temario."""
        response = client.get(f"/admin/preguntas/filtrar?temario_id={temario.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
    
    def test_obtener_pregunta(self, client, preguntas):
        """Debe obtener una pregunta por ID."""
        response = client.get(f"/admin/pregunta/{preguntas[0].id}")
        
        assert response.status_code == 200
        data = response.json()
        assert "enunciado" in data
        assert "opciones" in data
    
    def test_obtener_pregunta_inexistente(self, client):
        """Debe devolver 404 para pregunta inexistente."""
        response = client.get("/admin/pregunta/99999")
        
        assert response.status_code == 404
    
    def test_aprobar_pregunta(self, client, db, tema, temario):
        """Debe aprobar una pregunta pendiente."""
        from app.models.pregunta import Pregunta
        
        pregunta = Pregunta(
            tema_id=tema.id,
            temario_id=temario.id,
            contenido={
                "enunciado": "Pregunta pendiente",
                "opciones": [
                    {"texto": "A", "correcta": True},
                    {"texto": "B", "correcta": False}
                ]
            },
            estado="pendiente",
            activa=False
        )
        db.add(pregunta)
        db.commit()
        db.refresh(pregunta)
        
        response = client.patch(f"/admin/preguntas/{pregunta.id}/aprobar")
        
        assert response.status_code == 200
        data = response.json()
        assert data["mensaje"] == "Pregunta aprobada"
        assert data["pregunta_id"] == pregunta.id

    def test_rechazar_pregunta(self, client, db, tema, temario):
        """Debe rechazar una pregunta."""
        from app.models.pregunta import Pregunta
        
        pregunta = Pregunta(
            tema_id=tema.id,
            temario_id=temario.id,
            contenido={"enunciado": "Test", "opciones": []},
            estado="pendiente",
            activa=False
        )
        db.add(pregunta)
        db.commit()
        db.refresh(pregunta)
        
        response = client.patch(f"/admin/preguntas/{pregunta.id}/rechazar")
        
        assert response.status_code == 200
        data = response.json()
        assert data["mensaje"] == "Pregunta rechazada"
        assert data["pregunta_id"] == pregunta.id
    
    def test_buscar_tema(self, client, temario, bloque, tema):
        """Debe buscar un tema por temario, bloque y número."""
        response = client.get(
            f"/admin/tema?temario_id={temario.id}&bloque_num={bloque.numero}&tema_num={tema.numero}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["tema_id"] == tema.id
        assert data["titulo"] == tema.titulo
    
    def test_buscar_tema_inexistente(self, client, temario, bloque):
        """Debe devolver 404 para tema inexistente."""
        response = client.get(
            f"/admin/tema?temario_id={temario.id}&bloque_num={bloque.numero}&tema_num=999"
        )
        
        assert response.status_code == 404
    
    def test_listar_reportes(self, client):
        """Debe listar reportes."""
        response = client.get("/admin/reportes?estado=pendiente")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    # Tests CRUD Temarios

    def test_crear_temario(self, client):
        """Debe crear un temario."""
        response = client.post(
            "/admin/temarios",
            params={"nombre": "Nuevo Temario", "descripcion": "Descripción test"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["nombre"] == "Nuevo Temario"
        assert data["mensaje"] == "Temario creado"

    def test_obtener_temario(self, client, temario):
        """Debe obtener un temario con estadísticas."""
        response = client.get(f"/admin/temarios/{temario.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == temario.id
        assert "estadisticas" in data

    def test_editar_temario(self, client, temario):
        """Debe editar un temario."""
        response = client.put(
            f"/admin/temarios/{temario.id}",
            params={"nombre": "Temario Editado"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["nombre"] == "Temario Editado"
        assert data["mensaje"] == "Temario actualizado"

    def test_eliminar_temario(self, client, db):
        """Debe eliminar un temario sin usuarios."""
        from app.models.tema import Temario
        
        temario = Temario(nombre="Para eliminar")
        db.add(temario)
        db.commit()
        db.refresh(temario)
        
        response = client.delete(f"/admin/temarios/{temario.id}")
        
        assert response.status_code == 200
        assert response.json()["mensaje"] == "Temario eliminado"

    def test_eliminar_temario_con_usuarios(self, client, temario, usuario_con_temario):
        """No debe eliminar temario con usuarios asignados."""
        response = client.delete(f"/admin/temarios/{temario.id}")
        
        assert response.status_code == 400
        assert "usuarios" in response.json()["detail"]

    # Tests CRUD Bloques

    def test_crear_bloque(self, client, temario):
        """Debe crear un bloque."""
        response = client.post(
            "/admin/bloques",
            params={"temario_id": temario.id, "numero": 99, "nombre": "Bloque Nuevo"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["numero"] == 99
        assert data["mensaje"] == "Bloque creado"

    def test_crear_bloque_duplicado(self, client, temario, bloque):
        """No debe crear bloque con número duplicado."""
        response = client.post(
            "/admin/bloques",
            params={"temario_id": temario.id, "numero": bloque.numero, "nombre": "Duplicado"}
        )
        
        assert response.status_code == 400
        assert "Ya existe" in response.json()["detail"]

    def test_obtener_bloque(self, client, bloque):
        """Debe obtener un bloque con estadísticas."""
        response = client.get(f"/admin/bloques/{bloque.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == bloque.id
        assert "estadisticas" in data

    def test_editar_bloque(self, client, bloque):
        """Debe editar un bloque."""
        response = client.put(
            f"/admin/bloques/{bloque.id}",
            params={"nombre": "Bloque Editado"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["nombre"] == "Bloque Editado"

    def test_eliminar_bloque(self, client, db, temario):
        """Debe eliminar un bloque."""
        from app.models.tema import Bloque
        
        bloque = Bloque(temario_id=temario.id, numero=99, nombre="Para eliminar", orden=99)
        db.add(bloque)
        db.commit()
        db.refresh(bloque)
        
        response = client.delete(f"/admin/bloques/{bloque.id}")
        
        assert response.status_code == 200
        assert response.json()["mensaje"] == "Bloque eliminado"

    # Tests CRUD Temas

    def test_crear_tema(self, client, bloque):
        """Debe crear un tema."""
        response = client.post(
            "/admin/temas",
            params={"bloque_id": bloque.id, "numero": 99, "titulo": "Tema Nuevo"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["numero"] == 99
        assert data["mensaje"] == "Tema creado"

    def test_crear_tema_duplicado(self, client, bloque, tema):
        """No debe crear tema con número duplicado."""
        response = client.post(
            "/admin/temas",
            params={"bloque_id": bloque.id, "numero": tema.numero, "titulo": "Duplicado"}
        )
        
        assert response.status_code == 400
        assert "Ya existe" in response.json()["detail"]

    def test_obtener_tema(self, client, tema):
        """Debe obtener un tema con estadísticas."""
        response = client.get(f"/admin/temas/{tema.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == tema.id
        assert "estadisticas" in data

    def test_editar_tema(self, client, tema):
        """Debe editar un tema."""
        response = client.put(
            f"/admin/temas/{tema.id}",
            json={"titulo": "Tema Editado"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["titulo"] == "Tema Editado"

    def test_editar_tema_conceptos(self, client, tema):
        """Debe editar los conceptos clave de un tema."""
        response = client.put(
            f"/admin/temas/{tema.id}",
            json={"conceptos_clave": ["nuevo1", "nuevo2"]}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "nuevo1" in data["conceptos_clave"]

    def test_eliminar_tema(self, client, db, bloque):
        """Debe eliminar un tema."""
        from app.models.tema import Tema
        
        tema = Tema(bloque_id=bloque.id, numero=99, titulo="Para eliminar", orden=99)
        db.add(tema)
        db.commit()
        db.refresh(tema)
        
        response = client.delete(f"/admin/temas/{tema.id}")
        
        assert response.status_code == 200
        assert response.json()["mensaje"] == "Tema eliminado"

    # Tests CRUD Preguntas

    def test_crear_pregunta(self, client, tema):
        """Debe crear una pregunta manualmente."""
        response = client.post(
            "/admin/preguntas",
            json={
                "tema_id": tema.id,
                "enunciado": "¿Pregunta de prueba?",
                "explicacion": "Explicación",
                "opciones": [
                    {"texto": "Opción A", "correcta": True},
                    {"texto": "Opción B", "correcta": False},
                    {"texto": "Opción C", "correcta": False},
                    {"texto": "Opción D", "correcta": False}
                ]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["estado"] == "pendiente"
        assert data["mensaje"] == "Pregunta creada"

    def test_crear_pregunta_sin_correcta(self, client, tema):
        """No debe crear pregunta sin opción correcta."""
        response = client.post(
            "/admin/preguntas",
            json={
                "tema_id": tema.id,
                "enunciado": "¿Test?",
                "opciones": [
                    {"texto": "Opción A", "correcta": False},
                    {"texto": "Opción B", "correcta": False}
                ]
            }
        )
        
        assert response.status_code == 400
        assert "correcta" in response.json()["detail"]

    def test_editar_pregunta(self, client, preguntas):
        """Debe editar una pregunta."""
        response = client.put(
            f"/admin/preguntas/{preguntas[0].id}",
            params={"estado": "aprobada", "activa": True}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["estado"] == "aprobada"
        assert data["activa"] == True

    def test_eliminar_pregunta_sin_respuestas(self, client, db, tema, temario):
        """Debe eliminar pregunta sin respuestas."""
        from app.models.pregunta import Pregunta
        
        pregunta = Pregunta(
            tema_id=tema.id,
            temario_id=temario.id,
            contenido={"enunciado": "Test", "opciones": []},
            estado="pendiente",
            activa=False
        )
        db.add(pregunta)
        db.commit()
        db.refresh(pregunta)
        
        response = client.delete(f"/admin/preguntas/{pregunta.id}")
        
        assert response.status_code == 200
        assert response.json()["mensaje"] == "Pregunta eliminada"

    def test_eliminar_pregunta_con_respuestas(self, client, preguntas, usuario, sesion_test):
        """No debe eliminar pregunta con respuestas."""
        # Crear respuesta para la pregunta
        client.post(
            "/tests/responder",
            params={"sesion_id": sesion_test.id, "usuario_id": usuario.id},
            json={
                "pregunta_id": preguntas[0].id,
                "opcion_elegida": 0,
                "tiempo_respuesta": 1.0
            }
        )
        
        response = client.delete(f"/admin/preguntas/{preguntas[0].id}")
        
        assert response.status_code == 400
        assert "respuestas" in response.json()["detail"]