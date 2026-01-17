# Lumen: Cognitive-Adaptive Content Recommendation Engine

**"Illuminate Intelligently"** – A mindful discovery platform that optimizes for *learning outcomes* and *mental clarity* rather than engagement metrics.

## 🚀 Overview

Lumen is a next-generation recommendation system that uses a **Digital Twin** to model the user's real-time cognitive state (Fatigue, Focus, Dopamine). It adapts the content feed and UI theme dynamically to prevent burnout and encourage flow states.

### Key Innovations

1. **Bio-Sensor & Digital Twin**: Simulates and tracks user fatigue/focus based on interaction telemetry.
2. **Reality Tuner**: Heuristic ranking engine that re-weights content based on cognitive capacity.
3. **Chameleon UI**: Generative interface that changes colors/theme based on "Mood" (e.g., Darker/Calmer when fatigued).
4. **Deep Research Agent (Linkup)**: Fetches high-signal academic papers/articles when curiosity is high.
5. **Semantic Search**: ChromaDB + SentenceTransformers for meaning-based retrieval.

---

## 📂 Submission Artifacts

### 1. [lumen_walkthrough.ipynb](./lumen_walkthrough.ipynb) (⭐️ PRIMARY)

This Jupyter Notebook is the **core submission artifact**. It demonstrates:

- End-to-end data pipeline (Ingestion -> Embedding -> Storage).
- Live simulation of the **Digital Twin** state machine.
- **Reality Tuner** re-ranking logic.
- **Chameleon UI** theme generation.
- **Linkup API** integration for web research.

### 2. [backend/lumen/models.py](./backend/lumen/models.py)

Core Pydantic models defining `ContentMetadata`, `CognitiveState`, and `UserInteraction`.

---

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.10+
- Node.js 18+ (for Frontend)
- OpenAI/Linkup API Keys (Optional for live fetch, Mock data provided)

### 1. Backend & Notebook Setup

```bash
# Clone repository
git clone https://github.com/nikhil2852/lumen.git
cd lumen

# Install dependencies with uv
# This creates the .venv and installs everything
uv sync
```

### 2. Run the Walkthrough Notebook

This is the best way to understand the system logic.

```bash
# Start Jupyter via uv
uv run jupyter notebook lumen_walkthrough.ipynb
```

### 3. Run the Full Stack App (Optional)

#### Backend (FastAPI)

```bash
# From root (runs uvicorn inside the managed environment)
cd backend
uv run python -m uvicorn main:app --reload
```

#### Frontend (Next.js)

```bash
# From root
cd frontend
npm install
npm run dev
```

Access the app at `http://localhost:3000`.

---

## 🏗️ Architecture

```mermaid
graph TD
    User((User)) -->|Interactions| Frontend[Next.js Frontend]
    
    subgraph Backend [Lumen Brain (FastAPI)]
        BioSensor[Bio-Sensor Engine]
        DigitalTwin[Digital Twin Core]
        RealityTuner[Reality Tuner]
        Chameleon[Chameleon UI]
        Ingest[Ingestion Pipeline]
    end

    Frontend -->|Telemetry| BioSensor
    BioSensor -->|Signals| DigitalTwin
    
    DigitalTwin -->|Cognitive State| RealityTuner
    DigitalTwin -->|State| Chameleon
    
    Linkup[Linkup API] -->|Search Results| Ingest
    YouTube[YouTube API] -->|Video Data| Ingest
    
    Ingest -->|Embeddings| ChromaDB[(ChromaDB Vector Store)]
    
    ChromaDB -->|Candidates| RealityTuner
    RealityTuner -->|Ranked Feed| Frontend
    Chameleon -->|Theming Rules| Frontend
```

---

## 🧠 Core Modules

| Module | Description |
| :--- | :--- |
| **`lumen.digital_twin`** | State machine managing Fatigue, Focus, and Dopamine levels. |
| **`lumen.reality_tuner`** | Ranking logic that adjusts weights (e.g., boosts "Calming" content when high fatigue). |
| **`lumen.chameleon_ui`** | Generates UI themes (colors, glassmorphism) from content mood & user state. |
| **`lumen.providers.linkup`** | Interface for deep web search and academic paper retrieval. |
| **`lumen.chroma_manager`** | Manages Vector DB (Chroma) and Embedding Model (`all-MiniLM-L6-v2`). |

---

## 📊 Data & Mocks

Data is located in `backend/lumen/data/`:

- `sample_content.json`: Rich dataset containing YouTube videos, arXiv papers, and Tweets.
- `user_interactions.json`: Simulated telemetry logs showing a user transition from "Doom-scrolling" to "Flow".
- `recommendations.json`: Sample output from the Reality Tuner.

---

## 📜 License

MIT License. Built by Nikhil for the AI Applications Module.
