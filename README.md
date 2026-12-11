# Feladatkezelő mini alkalmazás CI/CD pipeline-nal

Egyszerű feladatkezelő (REST API + webes felület) Flask-kel, GitHub Actions pipeline-nal:
build → teszt → Docker image (GHCR) → telepítés sandbox környezetbe → füstteszt.

Helyi futtatás: `docker compose up --build`, majd http://localhost:8080
Tesztek: `pip install -r requirements-dev.txt && flake8 app tests && pytest --cov=app`
