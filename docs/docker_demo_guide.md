# Docker Demo Guide

Docker support is optional. It is intended for local static demo validation only.

```bash
docker compose -f docker-compose.demo.yml up --build
```

Open `http://localhost:8000/web_demo/decision_router.html`.

The container does not require GPU, live credentials, or expensive neural training.
