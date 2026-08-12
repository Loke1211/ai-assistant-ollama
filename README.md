# Chatbot Assistant with NLP + AI

A portfolio-ready Python chatbot assistant built with Flask, SQLite, NLP, OpenAI, Docker and GitHub Actions.

## Features

- AI-powered Python tutor that can handle arbitrary Python questions
- Python code generation and explanation
- Debugging/error explanations
- Python concepts, OOP, decorators, generators, async/await, testing, Flask, Pandas, NumPy and more
- Login/register
- SQLite conversation history
- REST API
- Responsive Bootstrap UI
- Local NLP fallback when no OpenAI key is configured
- Docker and Docker Compose
- GitHub Actions CI/CD

## 1. Local setup

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `.env` from `.env.example` and put your OpenAI API key in it:

```text
OPENAI_API_KEY=your-real-api-key
OPENAI_MODEL=gpt-5.5
```

Never commit `.env` or your API key to GitHub.

## 2. Test

```powershell
pytest
```

## 3. Run

```powershell
python app.py
```

Open http://127.0.0.1:5000

## 4. Docker

Build:

```powershell
docker build -t chatbot-assistant .
```

Run with your API key:

```powershell
docker run -d -p 5000:5000 --name chatbot-container -e OPENAI_API_KEY="YOUR_API_KEY" chatbot-assistant
```

Or use Docker Compose after creating `.env`:

```powershell
docker compose up --build
```

## 5. Docker Hub

```powershell
docker login
docker tag chatbot-assistant lokeshgembali/chatbot-assistant:latest
docker push lokeshgembali/chatbot-assistant:latest
```

## 6. GitHub Actions

Repository secrets:

- `DOCKER_USERNAME` = your Docker Hub username
- `DOCKER_PASSWORD` = your Docker Hub Personal Access Token

The CI/CD workflow tests the project and builds/pushes the Docker image on pushes to `main`.

The OpenAI API key is a runtime secret and should be configured separately on the deployment environment; it does not belong in the Docker image or Git repository.
