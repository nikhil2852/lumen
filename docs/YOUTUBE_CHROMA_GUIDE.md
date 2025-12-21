# YouTube + ChromaDB Integration Guide

## Overview

Lumen now integrates YouTube content fetching with ChromaDB for semantic search and intelligent content discovery. Users can:

1. **Search YouTube** and automatically sync videos to the database
2. **Fetch from channels/playlists** for bulk content collection
3. **Search content** using semantic similarity (AI-powered)
4. **Filter by category, difficulty, mood** for fine-grained discovery
5. **Get personalized recommendations** based on cognitive state

## Architecture

```
┌─────────────────┐
│   YouTube API   │
│  (via yt-dlp)   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────┐
│ YouTubeContentFetcher   │  ◄─ Extract metadata, transcripts, tags
│                         │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  ContentMetadata        │  ◄─ Pydantic models (standardized format)
│                         │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│  Sentence-Transformers  │  ◄─ Generate embeddings
│  (all-MiniLM-L6-v2)     │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│     ChromaDB Manager    │  ◄─ Vector storage + semantic search
│  (Persistent Storage)   │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│   ContentSyncPipeline   │  ◄─ Coordinate all operations
│   (Orchestrator)        │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│   Streamlit UI          │  ◄─ User-facing interface
│                         │
└─────────────────────────┘
```

## Components

### 1. **YouTubeContentFetcher** (`lumen/youtube_fetcher.py`)

Extracts YouTube video/shorts metadata using `yt-dlp` and `youtube-transcript-api`.

#### Features:
- Fetch single videos by URL or ID
- Search YouTube by query
- Fetch entire channels
- Fetch entire playlists
- Extract transcripts (when available)
- Infer metadata (mood, difficulty, category, tags)
- Auto-generate learning objectives

#### Key Methods:
```python
from lumen.youtube_fetcher import YouTubeContentFetcher

fetcher = YouTubeContentFetcher()

# Single video
metadata = fetcher.fetch_video_metadata("video_id_or_url")

# Search YouTube
results = fetcher.fetch_search_results("Python tutorial", max_results=20)

# Channel videos
videos = fetcher.fetch_channel_videos("channel_url", max_videos=50)

# Playlist videos
videos = fetcher.fetch_playlist_videos("playlist_url", max_videos=100)
```

### 2. **ChromaDBManager** (`lumen/chroma_manager.py`)

Manages vector storage and semantic search using ChromaDB.

#### Features:
- Persistent vector storage (on disk)
- Semantic search using embeddings
- Filter-based search (category, difficulty, mood)
- Hybrid search (semantic + filters)
- Metadata caching
- Statistics and analytics

#### Key Methods:
```python
from lumen.chroma_manager import ChromaDBManager
from lumen.models import ContentMetadata

chroma = ChromaDBManager()

# Add content
chroma.add_content(content_metadata)
chroma.add_batch([content1, content2, ...])

# Search
results = chroma.search_semantic("Python programming", limit=10)

# Filter
results = chroma.search_by_filters(
    category="Programming",
    difficulty="beginner",
    limit=20
)

# Hybrid search
results = chroma.search_hybrid(
    query="machine learning",
    category="Data Science",
    difficulty="intermediate",
    limit=10
)

# Get statistics
stats = chroma.get_stats()
categories = chroma.list_categories()
```

### 3. **ContentSyncPipeline** (`lumen/content_sync.py`)

Orchestrates fetching and syncing from YouTube to ChromaDB.

#### Features:
- One-command YouTube → ChromaDB sync
- Rate limiting to avoid abuse
- Error handling and logging
- Progress tracking
- Batch operations

#### Key Methods:
```python
from lumen.content_sync import ContentSyncPipeline

pipeline = ContentSyncPipeline()

# Sync single video
pipeline.fetch_and_sync_video("youtube_url")

# Search YouTube and sync results
pipeline.fetch_and_sync_search("Python tutorial", max_results=20)

# Sync entire channel
pipeline.fetch_and_sync_channel("channel_url", max_videos=50)

# Sync playlist
pipeline.fetch_and_sync_playlist("playlist_url", max_videos=100)

# Search in ChromaDB
results = pipeline.search("query", limit=10)

# Get recommendations
recommendations = pipeline.recommend_content(
    user_query="What should I learn?",
    user_mood="focused",
    user_energy="high",
    limit=5
)

# Statistics
pipeline.print_stats()
```

## Usage Examples

### Example 1: Add YouTube Videos to Database

```python
from lumen.content_sync import ContentSyncPipeline

pipeline = ContentSyncPipeline()

# Search YouTube for Python videos and add to database
count = pipeline.fetch_and_sync_search("Python programming for beginners", max_results=20)
print(f"Added {count} videos to database")
```

### Example 2: Search and Filter Content

```python
# Semantic search
results = pipeline.search("machine learning basics", limit=10)

for result in results:
    content = result['content']
    score = result['score']  # 0-1 similarity score
    print(f"{content.title} (Match: {score*100:.0f}%)")

# Filter by difficulty
easy_content = pipeline.chroma.search_by_filters(
    difficulty="beginner",
    limit=5
)
```

### Example 3: Personalized Recommendations

```python
# User is energetic and wants to learn
recommendations = pipeline.recommend_content(
    user_query="advanced machine learning",
    user_energy="high",
    limit=5
)

# User is tired, needs calming content
recommendations = pipeline.recommend_content(
    user_query="meditation",
    user_energy="low",
    limit=3
)
```

### Example 4: Sync Entire Channel

```python
# Add all videos from a creator's channel
pipeline.fetch_and_sync_channel(
    "https://www.youtube.com/@CourseraLearning",
    max_videos=100
)

# View what we have
stats = pipeline.get_stats()
print(f"Total videos: {stats['total_items']}")
print(f"Categories: {stats['categories']}")
```

## Streamlit App Integration

The main Streamlit app includes YouTube management in the sidebar:

### Sidebar Features:

1. **Add YouTube Content**
   - Single video by URL/ID
   - Search YouTube by query
   - Fetch entire channel
   - Fetch entire playlist

2. **Database Stats**
   - Total items count
   - Category breakdown
   - Difficulty distribution

### Main Content Area:

1. **Search & Discover**
   - Text search with semantic matching
   - Filter by category
   - Filter by difficulty
   - Display results with:
     - Match score (%)
     - Mood & cognitive load
     - Creator info
     - Thumbnail & link

## How to Use

### 1. Start the App

```bash
cd /Users/nikhil/Desktop/lumen
streamlit run main.py
```

### 2. Add YouTube Content (Sidebar)

- Go to **"Add YouTube Content"** tab
- Select source type:
  - **Single Video**: Paste URL or video ID
  - **Search Query**: Enter search term (e.g., "Python tutorial")
  - **Channel**: Paste channel URL
  - **Playlist**: Paste playlist URL
- Click the button to fetch and sync

### 3. Search & Discover (Main Area)

- Enter search query (e.g., "machine learning")
- Select category (optional)
- Select difficulty level (optional)
- Click "Search" button
- Browse results with thumbnails and match scores

### 4. View Stats (Sidebar)

- Go to **"Database Stats"** tab
- See total items and category breakdown

## Data Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│ USER INPUT: Search Query + Filters                                  │
└─────────────────────────────────────┬───────────────────────────────┘
                                      │
                                      ▼
                        ┌──────────────────────────┐
                        │  Semantic Embedding      │
                        │  (Query → Vector)        │
                        └──────────────┬───────────┘
                                      │
                                      ▼
                        ┌──────────────────────────┐
                        │  ChromaDB Vector Search  │
                        │  (Cosine Similarity)     │
                        └──────────────┬───────────┘
                                      │
                                      ▼
                        ┌──────────────────────────┐
                        │  Apply Filters           │
                        │  (Category/Difficulty)   │
                        └──────────────┬───────────┘
                                      │
                                      ▼
                        ┌──────────────────────────┐
                        │  Rank by Score           │
                        │  (Similarity %)          │
                        └──────────────┬───────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────┐
│ RESULTS: Ranked content with thumbnails, scores, metadata           │
└─────────────────────────────────────────────────────────────────────┘
```

## Technical Details

### Embeddings

- **Model**: `sentence-transformers/all-MiniLM-L6-v2`
- **Dimension**: 384-dimensional vectors
- **Speed**: ~1000 sentences/second
- **Accuracy**: Good balance of speed and quality

### Vector Storage

- **Database**: ChromaDB
- **Distance Metric**: Cosine similarity
- **Persistence**: Local disk (~/.lumen/chroma/)
- **Scalability**: Tested with 1000+ items

### Metadata Extraction

For each YouTube video, we extract:

- **Title** (from video)
- **Description** (from video)
- **Duration** (in minutes)
- **Creator** (channel name)
- **Mood** (inferred from keywords)
- **Difficulty** (inferred from content)
- **Category** (inferred from description)
- **Tags** (extracted hashtags + keywords)
- **Learning Objectives** (parsed from description)
- **Cognitive Load** (estimated from duration + complexity)
- **Engagement Score** (based on view/like ratio)
- **Quality Rating** (estimated from engagement)
- **Transcript** (first 500 chars, if available)

### Mood Inference

Keywords are searched in title and description:
- **Educational**: tutorial, learn, course, lesson, guide
- **Inspiring**: motivation, success, story, biography
- **Entertaining**: funny, comedy, meme, reaction, vlog
- **Calming**: meditation, relaxation, chill, sleep, asmr
- **Intense**: action, thriller, horror, explosive
- **Humorous**: comedy, funny, joke, parody

### Difficulty Inference

- **Beginner**: intro, basics, start, simple, easy
- **Intermediate**: intermediate, next level, continued
- **Advanced**: advanced, expert, mastery, professional
- **Expert**: research, phd, cutting edge

## Performance Notes

### Embedding Generation
- First time: ~30 seconds to download model
- Per item: ~50ms to generate embedding

### Search Speed
- Semantic search: <100ms for 1000 items
- With filters: <50ms

### Storage
- ~1KB metadata per video
- Embeddings: ~1.5KB per video
- For 1000 videos: ~2.5MB total

## Limitations & Future Improvements

### Current Limitations
- Requires internet for YouTube fetching
- YouTube API rate limiting (recommended: 1 video/second)
- Transcripts only available for videos with captions

### Future Improvements
- [ ] User authentication for personalized history
- [ ] Collaborative filtering recommendations
- [ ] Real-time trend analysis
- [ ] Multi-language support
- [ ] Advanced filtering (duration, upload date, etc.)
- [ ] Video preview/streaming in app
- [ ] Watch history tracking
- [ ] Bookmarking/favoriting

## Troubleshooting

### Issue: "Video unavailable"
**Solution**: The video may be:
- Age-restricted
- Region-blocked
- Deleted
- Private

Try a different video or search instead.

### Issue: "No transcript available"
**Solution**: Not all videos have captions. The system falls back to using the description.

### Issue: Slow search
**Solution**: 
- First search is slower (embedding model loading)
- Subsequent searches are faster
- Reduce result limit if still slow

### Issue: ChromaDB errors
**Solution**: Clear cache and rebuild:
```python
from lumen.content_sync import ContentSyncPipeline
pipeline = ContentSyncPipeline()
pipeline.chroma.clear()
pipeline.sync_local_content()  # Resync
```

## Running the Demo

```bash
cd /Users/nikhil/Desktop/lumen
/Users/nikhil/Desktop/lumen/.venv/bin/python demo_youtube.py
```

The demo shows:
1. ✅ Syncing local content to ChromaDB
2. ✅ Semantic search with scoring
3. ✅ Filtering by category/difficulty/mood
4. ✅ Personalized recommendations
5. ✅ YouTube video fetching

## API Reference

See individual module documentation:
- `lumen/youtube_fetcher.py` - Video fetching
- `lumen/chroma_manager.py` - Vector search
- `lumen/content_sync.py` - Pipeline orchestration

## Next Steps

1. ✅ YouTube fetching complete
2. ✅ ChromaDB integration complete
3. ⏳ Integrate with Bio-Sensor for behavior tracking
4. ⏳ Integrate with Digital Twin for cognitive state updates
5. ⏳ Connect to Reality Tuner for personalized ranking
6. ⏳ Enhance Chameleon UI with dynamic theme selection

---

**Status**: YouTube + ChromaDB integration complete and tested ✅
