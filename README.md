# 🐳 Docker Fullstack Demo

[![Docker publish](https://github.com/PedroMAlex/docker-fullstack-demo/actions/workflows/docker-publish.yml/badge.svg)](https://github.com/PedroMAlex/docker-fullstack-demo/actions/workflows/docker-publish.yml)

Projeto de estudo para colocar em prática conceitos de Docker em um ambiente
fullstack completo: **React** (frontend) + **Flask** (backend/API) +
**PostgreSQL** (banco de dados) + **Redis** (cache) + **Nginx** (proxy reverso),
orquestrados com **Docker Compose**, com pipeline de **CI/CD via GitHub Actions**
publicando as imagens automaticamente no Docker Hub.

## 📐 Arquitetura

```
                    ┌────────────┐
   Usuário  ──────► │   Nginx    │  (proxy reverso, porta 80)
                    └─────┬──────┘
                          │
          ┌───────────────┼────────────────┐
          ▼                                ▼
   ┌─────────────┐                  ┌─────────────┐
   │  Frontend   │                  │   Backend   │
   │  (React)    │  /api/*  ──────► │   (Flask)   │
   └─────────────┘                  └──────┬──────┘
                                            │
                          ┌─────────────────┼─────────────────┐
                          ▼                                   ▼
                   ┌─────────────┐                    ┌─────────────┐
                   │ PostgreSQL  │                    │    Redis    │
                   └─────────────┘                    └─────────────┘
```

## 📁 Estrutura do projeto

```
.
├── backend/                # API Flask
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile          # multi-stage, usuário non-root, gunicorn
├── frontend/                # SPA React
│   ├── src/
│   ├── Dockerfile          # build + nginx (produção)
│   └── Dockerfile.dev      # servidor de dev com hot-reload
├── nginx/
│   ├── nginx.conf          # proxy reverso (produção: frontend em :80)
│   └── nginx.dev.conf      # proxy reverso (dev: CRA em :3000 + WebSocket do hot-reload)
├── docker-compose.yml            # serviços base
├── docker-compose.override.yml   # aplicado automaticamente em dev (hot-reload)
├── docker-compose.prod.yml       # aplicado explicitamente em produção
└── .github/workflows/
    └── docker-publish.yml  # build + push das imagens no Docker Hub
```

## 🚀 Como rodar em desenvolvimento

O `docker-compose.override.yml` é carregado **automaticamente**, então basta:

```bash
cp .env.example .env
docker compose up --build
```

- Frontend (hot-reload): http://localhost:3000
- Backend (API direta):  http://localhost:5000/api/health
- Via Nginx (proxy):      http://localhost:8080

## 🏭 Como rodar em "produção" localmente

Aqui usamos as imagens otimizadas (multi-stage) e ignoramos o override de dev:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

- Aplicação completa via Nginx: http://localhost

## 🔄 CI/CD

O workflow `.github/workflows/docker-publish.yml` builda as imagens de
**backend** e **frontend** e publica no Docker Hub a cada push na branch `main`.

### Configuração necessária no GitHub

Em *Settings → Secrets and variables → Actions*, adicione:

| Secret               | Descrição                              |
|----------------------|-----------------------------------------|
| `DOCKERHUB_USERNAME` | seu usuário do Docker Hub               |
| `DOCKERHUB_TOKEN`    | um Access Token gerado no Docker Hub    |

## 🧪 Endpoints da API

| Método | Rota                        | Descrição                          |
|--------|-----------------------------|-------------------------------------|
| GET    | `/api/health`                | Healthcheck                        |
| GET    | `/api/visits`                | Incrementa/lê contador no Redis    |
| GET    | `/api/messages`              | Lista mensagens salvas no Postgres |
| POST   | `/api/messages/<content>`    | Cria uma nova mensagem             |

## 🛠️ Tecnologias

- Docker & Docker Compose
- React 18
- Flask + Gunicorn
- PostgreSQL 16
- Redis 7
- Nginx
- GitHub Actions

## 📌 Próximos passos (ideias de evolução)

- Adicionar testes automatizados no pipeline (antes do build/push)
- Adicionar healthchecks no `docker-compose.yml`
- Migrar para Kubernetes (k3s/minikube) como exercício avançado
- Adicionar monitoramento (Prometheus + Grafana)
