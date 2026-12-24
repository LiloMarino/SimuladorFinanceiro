# Introdução para Devs

Bem-vindo ao guia de desenvolvimento do Simulador Financeiro!

## Sobre o Projeto

O Simulador Financeiro é uma aplicação full-stack que simula investimentos no mercado financeiro brasileiro. É um projeto open-source que combina:

- **Backend** em FastAPI, com PostgreSQL
- **Frontend** em React
- **Comunicação em tempo real** com Socket.IO
- **Dados reais** de mercado via yfinance

Quer contribuir? Defeito vai em Issue, ideia vai em Discussion, e o código vem depois do combinado: veja [Contribuindo](./contribuindo.md).

## Estrutura Geral

```
SimuladorFinanceiro/
├── backend/              # Python FastAPI + lógica de negócio
├── frontend/             # React + TypeScript
├── docs/                 # Documentação (este site)
├── scripts/              # Release, demonstração, OpenAPI e diagrama do banco
├── tests/                # Testes do backend (pytest)
├── main.py               # Entrypoint da aplicação
└── pyproject.toml        # Dependências Python (travadas no uv.lock)
```

## Stack Tecnológica

### Backend
- **FastAPI** — Framework web moderno
- **Uvicorn** — Servidor ASGI
- **SQLAlchemy** e **Alembic** — ORM e migrations do PostgreSQL
- **Socket.IO** — WebSockets para tempo real
- **yfinance** — Dados de mercado

### Frontend
- **React** — Biblioteca de UI
- **Shadcn** — Componentes pré-construídos
- **TypeScript** — Type safety
- **Vite** — Build tool
- **TailwindCSS** — Estilização
- **Recharts** — Gráficos


## Recursos Úteis

- [Repositório GitHub](https://github.com/LiloMarino/SimuladorFinanceiro)
- [Issues](https://github.com/LiloMarino/SimuladorFinanceiro/issues) — Defeitos conhecidos e o que já foi combinado
- [Discussions](https://github.com/LiloMarino/SimuladorFinanceiro/discussions) — Ideias e dúvidas
