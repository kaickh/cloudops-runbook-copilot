# CloudOps Runbook Copilot — Frontend

Vite + React + TypeScript + Tailwind SPA for the triage API.

## Prerequisites

- Node.js 18+
- Backend running on port 8000 (`make api` from repo root)

## Setup

```bash
npm install
cp .env.example .env   # optional; blank uses Vite proxy
npm run dev
```

Open the URL shown by Vite (default `http://localhost:5173`).

## Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Dev server with proxy to `:8000` |
| `npm run build` | Production build to `dist/` |
| `npm run preview` | Preview production build |

## API

Dev mode proxies `/health` and `/triage*` to `http://localhost:8000`. For a separate API host, set `VITE_API_BASE_URL` in `.env`.

Streaming uses `POST /triage/stream` with `fetch` + `ReadableStream` (not `EventSource`).
