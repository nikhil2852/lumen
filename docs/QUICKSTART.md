# 🚀 Quick Start Guide - Lumen

## What is Lumen?

Lumen is an **intelligent content discovery engine** that helps you find and organize videos, articles, and educational content based on your cognitive state (energy level, focus, mood).

## Installation & Setup

### 1. Prerequisites
- Python 3.13+
- macOS/Linux/Windows
- Internet connection (for YouTube features)

### 2. Install Dependencies

```bash
cd /Users/nikhil/Desktop/lumen

# Install all dependencies
pip install -r pyproject.toml
# OR
uv pip install chromadb yt-dlp youtube-transcript-api sentence-transformers
```

### 3. Start the App

```bash
streamlit run main.py
```

The app will open at: `http://localhost:8501`

## Key Features

### 🎬 Content Management (Sidebar)

1. **Add YouTube Content**
   - Search YouTube for videos
   - Add entire channels or playlists
   - Fetch individual videos

2. **Database Stats**
   - See how many videos you have
   - View categories and difficulty levels

### 🔍 Search & Discover (Main Area)

1. **Semantic Search**
   - Search by meaning, not just keywords
   - Example: "how to learn programming" finds Python tutorials

2. **Smart Filters**
   - **Category**: Programming, ML, Wellness, etc.
   - **Difficulty**: Beginner → Advanced
   - **Mood**: Educational, Calming, Inspiring, etc.

3. **Results Display**
   - Match score (how well it matches your search)
   - Video thumbnail
   - Creator name
   - Content mood & cognitive load
   - Direct link to video

## Common Use Cases

### 📚 Case 1: Learning Python

```
1. Open Lumen app
2. Sidebar → "Add YouTube Content" → "Search Query"
3. Enter: "Python tutorial for beginners"
4. Click "Search & Sync"
5. Main area → Search for "Python"
6. Filter by Difficulty: "beginner"
7. Browse and watch!
```

### 🧘 Case 2: Finding Relaxation Content

```
1. Main area → Search for "meditation"
2. Results automatically show calming content
3. Match scores help you pick the best one
4. Cognitive load shows how demanding it is (low = relaxing)
```

### 🤖 Case 3: Building a Learning Path

```
1. Sidebar → Add content for your learning goal
   - ML fundamentals
   - Deep learning basics
   - Neural networks
2. Content organized by difficulty
3. Follow the path step by step
```

## Demo

Run the demo to see everything in action:

```bash
/Users/nikhil/Desktop/lumen/.venv/bin/python demo_youtube.py
```

This shows:
- ✅ Loading 10 sample videos
- ✅ Semantic search in action
- ✅ Filtering by category/difficulty
- ✅ Personalized recommendations

## Data Structure

### What Gets Stored

For each video, Lumen stores:
```
{
  "id": "yt_abc123",
  "title": "Python Basics Tutorial",
  "description": "Learn Python from scratch...",
  "category": "Programming",
  "difficulty": "beginner",
  "mood": "educational",
  "duration_minutes": 45,
  "creator": "Code Academy",
  "url": "https://youtube.com/watch?v=abc123",
  "tags": ["python", "programming", "tutorial"],
  "cognitive_load": 0.3,        # 0 = easy, 1 = hard
  "engagement_score": 0.8,       # 0 = low, 1 = high
  "quality_rating": 4.5          # 0 = poor, 5 = excellent
}
```

### Where It's Stored

**Local File System**:
- Metadata: `~/.lumen/chroma/` (ChromaDB)
- Vector embeddings: Same directory
- Sample content: `lumen/data/sample_content.json`

## Architecture Overview

```
YouTube.com
    ↓
[YouTube Fetcher] ← Downloads metadata, transcripts
    ↓
[Data Cleaning] ← Infers mood, difficulty, category
    ↓
[Embeddings] ← Converts text to vectors for semantic search
    ↓
[ChromaDB] ← Stores vectors + metadata
    ↓
[Search Engine] ← User searches via Streamlit
    ↓
[Results Display] ← Shows best matches with scores
```

## Code Examples

### Python API

```python
from lumen.content_sync import ContentSyncPipeline

# Initialize
pipeline = ContentSyncPipeline()

# Add videos from YouTube
pipeline.fetch_and_sync_search("Python tutorial", max_results=20)

# Search
results = pipeline.search("machine learning", limit=10)

for result in results:
    content = result['content']
    score = result['score']
    print(f"{content.title}: {score*100:.0f}% match")

# Filter by difficulty
beginners = pipeline.chroma.search_by_filters(
    difficulty="beginner",
    limit=5
)

# Get personalized recommendations
recs = pipeline.recommend_content(
    user_query="what should I learn?",
    user_energy="high",
    limit=5
)
```

## Project Structure

```
lumen/
├── main.py                    # Streamlit app entry point
├── lumen/
│   ├── models.py              # Pydantic data models
│   ├── data/                  # Local content storage
│   │   ├── __init__.py        # ContentDataManager
│   │   └── sample_content.json
│   ├── youtube_fetcher.py     # YouTube API integration
│   ├── chroma_manager.py      # Vector search database
│   ├── content_sync.py        # Pipeline orchestrator
│   ├── data_init.py           # Initialize data
│   ├── biosensor/             # (Coming) User behavior tracking
│   ├── digital_twin/          # (Coming) Cognitive state modeling
│   ├── reality_tuner/         # (Coming) Content ranking
│   ├── chameleon_ui/          # (Coming) Dynamic theming
│   └── narrative_engine/      # (Coming) Learning paths
├── docs/
│   └── PRD.md                 # Product requirements
├── DATA_LAYER_README.md       # Local content documentation
├── YOUTUBE_CHROMA_GUIDE.md    # YouTube integration guide
└── demo_youtube.py            # Demo script
```

## FAQ

### Q: Do I need a YouTube API key?
**A**: No! Lumen uses `yt-dlp` which doesn't require authentication.

### Q: Will it store my watch history?
**A**: Currently, no. It only stores content metadata, not viewing history. Future versions will include this.

### Q: Can I use my own videos?
**A**: Yes! You can manually add content via the data layer API or JSON files.

### Q: How much data does it use?
**A**: ~2-3MB per 1000 videos (metadata + embeddings).

### Q: Is it private?
**A**: Yes! Everything runs locally on your machine. No data is sent to external servers (except YouTube for fetching).

### Q: Can I delete videos from the database?
**A**: Yes, via the API:
```python
pipeline.chroma.clear()  # Clear all
```

## Troubleshooting

### "Streamlit not found"
```bash
# Make sure virtual environment is activated
/Users/nikhil/Desktop/lumen/.venv/bin/pip install streamlit
```

### "ModuleNotFoundError: No module named 'lumen'"
```bash
# Make sure you're in the right directory
cd /Users/nikhil/Desktop/lumen
```

### "ChromaDB errors"
```bash
# Clear and rebuild
python -c "from lumen.content_sync import ContentSyncPipeline; p = ContentSyncPipeline(); p.chroma.clear()"
```

### App is slow
- First run: Downloading embedding model (~30s)
- Subsequent runs: Much faster
- Search speed improves with fewer items in database

## Next Steps

1. ✅ **Try the demo**: `python demo_youtube.py`
2. ✅ **Start the app**: `streamlit run main.py`
3. ✅ **Add content**: Use sidebar to search YouTube
4. ✅ **Search content**: Use main area to find videos
5. ⏳ **Explore future features**: Bio-sensor, cognitive states, recommendations

## Resources

- **PRD**: `docs/PRD.md` - Full product requirements
- **Data Layer**: `DATA_LAYER_README.md` - Local content management
- **YouTube Integration**: `YOUTUBE_CHROMA_GUIDE.md` - Detailed technical guide
- **Demo**: `demo_youtube.py` - Example usage

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the relevant guide file
3. Run the demo to verify setup
4. Check GitHub issues (if applicable)

---

**Ready to discover content intelligently!** 🌟
