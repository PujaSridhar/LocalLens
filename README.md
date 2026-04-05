# LocalLens

LocalLens is a vibe-first city discovery app. A user types a natural sentence like "I want a cozy indie cafe to work from near Alfama in Lisbon," and the app returns a ranked shortlist of venues plus a human neighborhood snapshot.

This starter includes:

- A FastAPI backend with a 4-stage "agent" pipeline
- A React + Vite frontend with a warm beige UI
- Live Google Places search for global venue discovery
- Optional Foursquare enrichment for categories and locality hints

## Project Structure

```text
locallens/
├── backend/
│   ├── agents/
│   ├── tools/
│   ├── crew.py
│   ├── errors.py
│   ├── main.py
│   ├── models.py
│   ├── settings.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Run Locally

### Backend

```bash
cd /Users/Pujasridhar/Downloads/mojo/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd /Users/Pujasridhar/Downloads/mojo/frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Demo Prompts

- `I'm in Lisbon and want a cozy independent coffee shop to work from, nothing corporate, maybe with art on the walls near Alfama`
- `Need a quiet dinner spot in Austin for a low-key date night, not too expensive, somewhere that feels local`
- `Show me a sunny brunch place in Seoul where I can bring a friend from out of town`

## API Notes

The backend now expects real API keys. It does not use demo fallback venues anymore.

Required:

- `GOOGLE_PLACES_API_KEY`

Optional:

- `FOURSQUARE_API_KEY`
- `GROQ_API_KEY`
- `WALKSCORE_API_KEY`

Add them to `backend/.env`.

## Future Upgrades

- Plug in CrewAI task orchestration
- Use Groq for richer query interpretation and vibe matching
- Add live map search and transit distance
- Save searches and favorite neighborhoods
- Prioritize hidden gems by small-business weighting
