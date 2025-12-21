
from fastapi.testclient import TestClient
from api import app


def test_all():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        if not data["pipeline_initialized"]:
            print("Pipeline NOT initialized according to health check")
        assert data["pipeline_initialized"] is True
        print("Health check passed (Pipeline Ready)")

        # Stats
        response = client.get("/stats")
        if response.status_code != 200:
            print(f"Stats Failed: {response.status_code} - {response.text}")
        assert response.status_code == 200
        data = response.json()
        assert "total_items" in data
        print(f"Stats passed: {data['total_items']} items")

        # Search
        response = client.get("/content/search?query=python&limit=5")
        assert response.status_code == 200

        assert isinstance(response.json(), list)
        print("Search passed") 

if __name__ == "__main__":
    test_all()    
