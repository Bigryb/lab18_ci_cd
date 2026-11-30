from app.main import app


def test_index():
    with app.test_client() as client:
        response = client.get("/")

        assert response.status_code == 200
        assert response.json["service"] == "robot-control"


def test_health():
    with app.test_client() as client:
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json["status"] == "ok"


def test_move():
    with app.test_client() as client:
        response = client.get("/move?remaining=2&obstacle=1")

        assert response.status_code == 200
        assert response.json["speed"] == 0.1
        assert response.json["status"] == "moving"


def test_stop():
    with app.test_client() as client:
        response = client.get("/move?remaining=2&obstacle=0.1")

        assert response.status_code == 200
        assert response.json["speed"] == 0.0
        assert response.json["status"] == "stopped"


def test_invalid_input():
    with app.test_client() as client:
        response = client.get("/move?remaining=abc&obstacle=1")

        assert response.status_code == 400
