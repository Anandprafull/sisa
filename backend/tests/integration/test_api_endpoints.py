"""
Integration Tests - API Endpoints
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


class TestAnalyzeEndpoint:
    def test_analyze_text_basic(self, client):
        response = client.post("/api/analyze", json={
            "input_type": "text",
            "content": "Just some plain text with no sensitive data",
            "options": {
                "mask_output": False,
                "use_ai": False,
                "block_on_critical": True,
                "enable_log_analysis": False,
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data
        assert "findings" in data
        assert "risk_score" in data
        assert "risk_level" in data

    def test_analyze_detects_email(self, client):
        response = client.post("/api/analyze", json={
            "input_type": "text",
            "content": "Contact me at john@example.com",
            "options": {
                "mask_output": False,
                "use_ai": False,
                "block_on_critical": True,
                "enable_log_analysis": False,
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["findings"]) > 0

    def test_analyze_detects_password(self, client):
        response = client.post("/api/analyze", json={
            "input_type": "text",
            "content": "password='secret123'",
            "options": {
                "mask_output": False,
                "use_ai": False,
                "block_on_critical": True,
                "enable_log_analysis": False,
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        assert any(f["severity"] == "critical" for f in data["findings"])

    def test_analyze_with_masking(self, client):
        response = client.post("/api/analyze", json={
            "input_type": "text",
            "content": "Email: test@test.com Password: secret123",
            "options": {
                "mask_output": True,
                "use_ai": False,
                "block_on_critical": True,
                "enable_log_analysis": False,
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["masked_content"] is not None
        assert "test@test.com" not in data["masked_content"]


class TestHealthEndpoint:
    def test_health_check(self, client):
        response = client.get("/api/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] in ["ok", "degraded"]


class TestPatternsEndpoint:
    def test_patterns_list(self, client):
        response = client.get("/api/patterns")
        
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert data["total"] > 0
        assert "categories" in data
