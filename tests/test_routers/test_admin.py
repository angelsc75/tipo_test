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
        
        # Crear pregunta pendiente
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