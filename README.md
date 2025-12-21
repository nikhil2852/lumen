# Lumen

**Illuminate Intelligently** - A cognitive-adaptive content recommendation engine that brings clarity, structure, and purpose to digital consumption.

## Overview

Lumen is a next-generation content discovery platform that:

**Fetches content** from YouTube (videos, shorts, playlists)  
**Stores intelligently** using ChromaDB vector database  
**Searches semantically** with AI-powered embeddings  
**Recommends adaptively** based on cognitive state  
**Displays beautifully** with Streamlit web UI  

## Quick Start

```bash
# Clone and setup
cd /Users/nikhil/Desktop/lumen

# Install dependencies
pip install -r pyproject.toml

# Run the app
streamlit run main.py

# Or run the demo
python demo_youtube.py
```

Then open `http://localhost:8501` in your browser!

## Documentation

| Document | Purpose |
|----------|---------|
| **[QUICKSTART.md](./docs/QUICKSTART.md)** | **Start here!** Installation, setup, common use cases |
| **[DATA_LAYER_README.md](./docs/DATA_LAYER_README.md)** | How to manage local content and data models |
| **[YOUTUBE_CHROMA_GUIDE.md](./docs/YOUTUBE_CHROMA_GUIDE.md)** | Detailed YouTube fetching and ChromaDB integration |
| **[docs/PRD.md](docs/PRD.md)** | Product requirements and vision |

## Architecture

### Four Core Engines

```text
┌─────────────────────────────────────────────────────────────────┐
│                         LUMEN                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. BIO-SENSOR ENGINE          → User behavior tracking         │
│     └─ Scroll speed, click latency, session duration            │
│                                                                 │
│  2. DIGITAL TWIN CORE          → Cognitive state modeling       │
│     └─ Fatigue, focus, dopamine load, attention stability       │
│                                                                 │
│  3. REALITY TUNER              → Content ranking & filtering    │
│     └─ Relevance, serendipity, cognitive fit                    │
│                                                                 │
│  4. CHAMELEON INTERFACE        → Dynamic UI theming             │
│     └─ Focus, Immersion, Rest modes                             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Data Pipeline

```text
YouTube.com → Fetch → Process → Embed → Store → Search → Display
             ↓        ↓        ↓       ↓       ↓       ↓
            Metadata  Clean    Infer  Vector  ChromaDB Streamlit
            Duration  Tags     Mood   384D    DB       UI
            Creator   Category Diff
```

## Project Structure

```text
lumen/
│
├── main.py                      # Streamlit web app entry point
├── demo_youtube.py              # Demo script
│
├── lumen/
│   ├── models.py                # Pydantic data models (ContentMetadata, etc)
│   │
│   ├── data/
│   │   ├── __init__.py          # ContentDataManager (local content)
│   │   ├── sample_content.json  # 10 sample videos/articles
│   │   └── datasets/            # Additional datasets
│   ├── data_init.py             # Data initialization
│   │
│   ├── youtube_fetcher.py       # Fetch videos from YouTube
│   ├── chroma_manager.py        # Vector search & storage
│   ├── content_sync.py          # Sync pipeline orchestrator
│   │
│   ├── biosensor/               # User behavior tracking
│   ├── digital_twin/            # Cognitive state modeling
│   ├── reality_tuner/           # Content ranking engine
│   ├── chameleon_ui/            # Dynamic UI theming
│   └── narrative_engine/        # Learning path management
│
├── docs/
│   └── PRD.md                   # Product requirements document
│
├── test_data.py                 # Data layer tests
├── pyproject.toml               # Dependencies
└── README.md                    # This file
```

## Core Features

### 1. YouTube Content Fetching

```python
from lumen.content_sync import ContentSyncPipeline

pipeline = ContentSyncPipeline()

# Search and sync videos
pipeline.fetch_and_sync_search("Python tutorial", max_results=20)

# Or sync entire channel
pipeline.fetch_and_sync_channel("https://www.youtube.com/@channel")

# Or sync playlist
pipeline.fetch_and_sync_playlist("https://www.youtube.com/playlist?list=...")
```

### 2. Semantic Search

```python
# Search by meaning, not just keywords
results = pipeline.search("machine learning basics", limit=10)

# With filters
results = pipeline.chroma.search_hybrid(
    query="what is deep learning?",
    category="AI",
    difficulty="intermediate",
    limit=5
)

# Results include:
# - Semantic similarity score (0-100%)
# - Video metadata (title, creator, duration)
# - Cognitive load estimate
# - Mood/difficulty level
```

### 3. Intelligent Filtering

```python
# By category
ai_videos = pipeline.chroma.search_by_filters(category="AI & Technology")

# By difficulty
beginner_videos = pipeline.chroma.search_by_filters(difficulty="beginner")

# By mood
calming_videos = pipeline.chroma.search_by_filters(mood="calming")
```

### 4. Personalized Recommendations

```python
# Smart recommendations based on user state
recommendations = pipeline.recommend_content(
    user_query="advanced algorithms",
    user_energy="high",  # Can be: high, low, or None
    limit=5
)

# Returns: [ContentMetadata, ContentMetadata, ...]
```

### 5. Local Content Management

```python
from lumen.data import ContentDataManager

manager = ContentDataManager()
manager.load_from_json("data/content.json")

# Search locally
python_videos = manager.search("Python")

# Filter
beginners = manager.get_by_difficulty(DifficultyLevel.BEGINNER)

# Export
manager.export_to_csv("output/content.csv")
```

## Data Models

### ContentMetadata

```python
ContentMetadata(
    id="yt_abc123",
    title="Python Basics",
    description="Learn Python from scratch",
    content_type=ContentType.VIDEO,
    category="Programming",
    difficulty=DifficultyLevel.BEGINNER,
    mood=ContentMood.EDUCATIONAL,
    duration_minutes=45,
    url="https://youtube.com/watch?v=abc123",
    tags=["python", "programming", "tutorial"],
    cognitive_load=0.3,  # 0-1, 0=easy
    engagement_score=0.8,  # 0-1
    quality_rating=4.5,  # 0-5
    creator="Code Academy",
)
```

### CognitiveState

```python
CognitiveState(
    fatigue_level=0.3,        # 0=fresh, 1=exhausted
    focus_level=0.7,          # 0=distracted, 1=hyperfocused
    dopamine_load=0.4,        # 0=low, 1=saturated
    attention_stability=0.6,  # Consistency
    learning_momentum=0.5,    # Growth rate
    knowledge_growth=0.2,     # Cumulative progress
)
```

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Frontend** | Streamlit | Web UI |
| **Backend** | Python 3.13 | Core logic |
| **Data Models** | Pydantic v2 | Type safety |
| **YouTube Fetch** | yt-dlp | Video metadata extraction |
| **Transcripts** | youtube-transcript-api | Transcript retrieval |
| **Embeddings** | Sentence-Transformers | Semantic vectors |
| **Vector DB** | ChromaDB | Search & storage |
| **Dependencies** | google-api-python-client | Google Calendar integration (future) |

## Performance

| Operation | Speed | Notes |
|-----------|-------|-------|
| Embedding Generation | ~50ms per video | First run: 30s to download model |
| Semantic Search | <100ms | For 1000 items |
| Vector DB Operations | <50ms | Cosine similarity search |
| YouTube Fetch | ~1-2s per video | Network dependent |

## Storage

| Item | Size |
|------|------|
| Metadata per video | ~1KB |
| Embeddings per video | ~1.5KB |
| 1000 videos total | ~2.5MB |
| Sample dataset (10 items) | ~50KB |

## Usage Examples

### Example 1: Learning Path

```python
pipeline = ContentSyncPipeline()

# Add learning material
pipeline.fetch_and_sync_search("Python basics", max_results=30)
pipeline.fetch_and_sync_search("Data structures", max_results=30)
pipeline.fetch_and_sync_search("Algorithms", max_results=30)

# Get recommendations for each level
basics = pipeline.recommend_content("Python basics", user_energy="high", limit=5)
intermediate = pipeline.recommend_content("Data structures", limit=5)
advanced = pipeline.recommend_content("Algorithms", limit=5)
```

### Example 2: Wellness Content

```python
# Add relaxation content
pipeline.fetch_and_sync_search("meditation", max_results=20)
pipeline.fetch_and_sync_search("yoga", max_results=20)
pipeline.fetch_and_sync_search("ASMR", max_results=20)

# Get recommendations for tired user
calm = pipeline.recommend_content("relax", user_energy="low", limit=3)
```

### Example 3: Build Custom Database

```python
from lumen.data import ContentDataManager
from lumen.models import ContentMetadata, ContentType, ContentMood

manager = ContentDataManager()

# Create custom content
my_video = ContentMetadata(
    id="custom_001",
    title="My Tutorial",
    description="...",
    content_type=ContentType.VIDEO,
    category="Programming",
    mood=ContentMood.EDUCATIONAL,
    difficulty=DifficultyLevel.INTERMEDIATE,
    url="https://example.com/video",
    cognitive_load=0.5,
    engagement_score=0.7,
)

# Add and export
manager.content_store[my_video.id] = my_video
manager.export_to_csv("my_content.csv")
```

## Testing

```bash
# Run data layer tests
python test_data.py

# Run the demo
python demo_youtube.py

# Run the app
streamlit run main.py
```

## Roadmap

### Completed

- [x] Data models & Pydantic validation
- [x] Local content management
- [x] YouTube fetching (yt-dlp integration)
- [x] ChromaDB vector storage
- [x] Semantic search with embeddings
- [x] Streamlit UI with sidebar
- [x] Sample dataset (10 items)
- [x] Demo script

### In Progress

- [ ] Bio-Sensor Engine (behavior tracking)
- [ ] Digital Twin (cognitive state)
- [ ] Reality Tuner (ranking engine)
- [ ] Chameleon UI (dynamic theming)

### Future

- [ ] User authentication
- [ ] Watch history tracking
- [ ] Collaborative filtering
- [ ] Multi-language support
- [ ] Advanced filtering (date, duration, etc)
- [ ] Video preview in app
- [ ] Bookmarking/favorites
- [ ] Trend analysis

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - See LICENSE file for details

## Author

Built by Nikhil as a cognitive-adaptive content recommendation engine.

## Acknowledgments

- [OpenAI](https://openai.com) - Inspiration for AI integration
- [Sentence-Transformers](https://www.sbert.net/) - Embedding models
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - YouTube fetching
- [Streamlit](https://streamlit.io/) - Web framework
- [Pydantic](https://docs.pydantic.dev/) - Data validation

## Support

- **Documentation**: See [QUICKSTART.md](QUICKSTART.md)
- **Technical Details**: See [YOUTUBE_CHROMA_GUIDE.md](YOUTUBE_CHROMA_GUIDE.md)
- **Data Layer**: See [DATA_LAYER_README.md](DATA_LAYER_README.md)
- **Requirements**: See [docs/PRD.md](docs/PRD.md)

---

**Current Status**: 🟢 Fully functional (v0.1.0)

**Demo Ready**: ✅ Run `python demo_youtube.py`

**App Ready**: ✅ Run `streamlit run main.py`

**Last Updated**: December 8, 2025

```bash

python -m  streamlit run main.py


```
