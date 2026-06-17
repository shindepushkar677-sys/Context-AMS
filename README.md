# Context-Aware Memory Engine

Full-stack AI system that simulates human-like memory:
- context-aware memory storage
- memory importance scoring
- dynamic retrieval (semantic + contextual)
- adaptive forgetting with time decay

## Architecture

```
CONTEXT_AMS/
  backend/
    app/
      api/routes.py
      core/{config.py,models.py}
      services/{embedding_service.py,memory_engine.py,utils.py}
      main.py
    scripts/{sample_memories.json,test_payloads.json}
    requirements.txt
  frontend/
    app/{api/chat/route.ts,layout.tsx,page.tsx,globals.css}
    components/{ChatPanel.tsx,MemoryGraphPanel.tsx,InsightsPanel.tsx,Sidebar.tsx,SeedBootstrap.tsx}
    lib/{api.ts,types.ts}
    package.json
```

## Backend Features

- Memory graph: nodes + edges with relationships.
- Node attributes: content, context tags, importance, timestamp, usage frequency.
- Importance scoring uses frequency, recency, and contextual relevance.
- Retrieval combines semantic similarity + context matching + importance weighting.
- Forgetting mechanism:
  - `importance = importance * exp(-lambda * time)`
  - adaptive lambda (`lambda / (1 + usage_frequency)`)
  - low-importance memories are downgraded or removed.
- Clustering groups similar memories for analysis.
- Explainability string: `"This response was based on X memories ..."`

## API Endpoints

- `POST /api/store_memory`
- `POST /api/retrieve_memory`
- `GET /api/memory_graph`
- `DELETE /api/forget_memory`
- `POST /api/seed` (sample data helper)

## Frontend Features

- Next.js app with dark glassmorphism UI.
- Streaming chat via Vercel AI SDK.
- Memory graph visualization (force-directed graph).
- Insights dashboard:
  - most used memories
  - decaying memories
  - cluster summary
- Sidebar navigation and Framer Motion animations.

## Run Instructions

### 1) Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 2) Frontend

```bash
cd frontend
npm install
copy .env.example .env.local
# set OPENAI_API_KEY in .env.local
# optionally set NEXT_PUBLIC_BACKEND_URL and BACKEND_URL
npm run dev
```

Open `http://localhost:3000`.

## Sample Curl

```bash
curl -X POST http://localhost:8000/api/store_memory \
  -H "Content-Type: application/json" \
  -d "{\"content\":\"Latency issue in retrieval service\",\"context_tags\":[\"perf\",\"backend\"]}"
```

```bash
curl -X POST http://localhost:8000/api/retrieve_memory \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"What do we know about latency?\",\"context_tags\":[\"perf\"],\"top_k\":3}"
```

## Patent-Oriented Components

- Context-weighted retrieval score fusion.
- Adaptive forgetting controlled by behavioral usage.
- Memory clustering for latent structure discovery.
- Explainable outputs tied to retrieved memory traces.
