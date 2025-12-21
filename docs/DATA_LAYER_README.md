# Lumen Data Layer Documentation

## Overview

The Lumen data layer handles all content management, including loading, cleaning, validating, and organizing content metadata (videos, movies, articles, tutorials, podcasts, books, etc.).

## Architecture

```
lumen/data/
├── __init__.py          # ContentDataManager class
├── sample_content.json  # Sample dataset with 10+ content items
└── datasets/            # (auto-created) Storage for additional datasets

lumen/models.py          # Pydantic data models
lumen/data_init.py       # Data initialization & loading script
```

## Key Components

### 1. **Pydantic Models** (`lumen/models.py`)

#### `ContentMetadata`
Core model representing any piece of content (video, movie, article, etc.)

**Fields:**
- `id` (str): Unique identifier
- `title` (str): Content title
- `description` (str): Brief description
- `content_type` (ContentType enum): video, movie, article, tutorial, podcast, book
- `category` (str): Primary category (e.g., "Python", "Machine Learning")
- `subcategories` (List[str]): Related topics
- `mood` (ContentMood enum): emotional tone (educational, inspiring, entertaining, calming, intense, humorous)
- `difficulty` (DifficultyLevel enum): beginner, intermediate, advanced, expert
- `duration_minutes` (Optional[int]): Length for videos/movies
- `url` (str): Source URL
- `thumbnail_url` (Optional[str]): Image URL
- `tags` (List[str]): Search tags
- `learning_objectives` (List[str]): Educational outcomes
- `engagement_score` (float 0-1): Expected engagement level
- `cognitive_load` (float 0-1): Intellectual demand
- `quality_rating` (Optional[float] 0-5): User/expert rating
- `creator` (Optional[str]): Creator/author name
- `metadata` (Dict): Custom fields

#### `CognitiveState`
Represents user's current mental state

**Fields:**
- `fatigue_level` (0-1): Exhaustion level
- `focus_level` (0-1): Concentration level
- `dopamine_load` (0-1): Stimulation saturation
- `attention_stability` (0-1): Consistency of focus
- `learning_momentum` (0-1): Growth trajectory
- `knowledge_growth` (0-1): Cumulative learning progress

#### `UserProfile`
User preferences and state tracking

**Fields:**
- `user_id` (str): Unique user ID
- `preferred_categories` (List[str]): Favorite topics
- `serendipity_level` (0-1): Desire for discovery
- `complexity_preference` (0-1): Preferred difficulty
- `learning_goals` (List[str]): User objectives
- `cognitive_state` (CognitiveState): Current mental state
- `interaction_history` (List[UserBehaviorSignal]): Past interactions
- `viewed_content_ids` (List[str]): Already seen content

### 2. **ContentDataManager** (`lumen/data/__init__.py`)

Handles all content loading, cleaning, and retrieval operations.

#### Loading Data

```python
from pathlib import Path
from lumen.data import ContentDataManager

manager = ContentDataManager()

# Load from JSON
contents = manager.load_from_json(Path("lumen/data/sample_content.json"))

# Load from CSV
contents = manager.load_from_csv(Path("data/content.csv"))
```

#### Data Cleaning & Validation

Automatically handles:
- ID generation for items without IDs
- Enum normalization (content_type, mood, difficulty)
- List parsing from comma-separated strings
- Score normalization to valid ranges (0-1)
- Missing field defaults
- Type conversion

```python
# Cleans raw data automatically during load
raw_data = {
    "title": "Python Basics",
    "content_type": "VIDEO",  # Normalized to enum
    "tags": "python, programming, tutorial",  # Split to list
    "cognitive_load": "0.5",  # Converted to float
}
content = manager._clean_and_validate(raw_data)
```

#### Searching & Filtering

```python
# Text search
results = manager.search("Python")

# Filter by category
python_content = manager.get_by_category("Programming")

# Filter by difficulty
beginners = manager.get_by_difficulty(DifficultyLevel.BEGINNER)

# Filter by mood
calming = manager.get_by_mood(ContentMood.CALMING)

# Filter by tag
ml_content = manager.get_by_tag("machine-learning")

# Get all content
all_content = manager.get_all()
```

#### Export Data

```python
# Export to JSON
manager.export_to_json(Path("output/content.json"))

# Export to CSV
manager.export_to_csv(Path("output/content.csv"))
```

#### Statistics

```python
stats = manager.get_stats()
# Returns:
# {
#   "total_items": 10,
#   "categories": ["Programming", "ML", ...],
#   "avg_duration": 85.3,
#   "difficulty_distribution": {...},
#   "mood_distribution": {...}
# }
```

## Sample Dataset

**Location:** `lumen/data/sample_content.json`

**Contents:**
- 10 sample items covering multiple content types
- 9 categories: Programming, ML, Deep Learning, Documentary, Web Dev, Wellness, Sci-Fi, AI & Tech, Self-Help
- Difficulty range: beginner → advanced
- Mood range: educational → calming → intense
- Realistic metadata with URLs, creators, ratings

**Sample Item Structure:**
```json
{
  "id": "vid_001",
  "title": "Python Basics - Variables and Data Types",
  "description": "Introduction to Python...",
  "content_type": "video",
  "category": "Programming",
  "subcategories": ["Python", "Beginner"],
  "mood": "educational",
  "difficulty": "beginner",
  "duration_minutes": 45,
  "url": "https://www.youtube.com/watch?v=example1",
  "tags": ["python", "programming", "basics", "tutorial"],
  "learning_objectives": ["Understand Python syntax", "Learn data types"],
  "engagement_score": 0.8,
  "cognitive_load": 0.3,
  "quality_rating": 4.5,
  "creator": "Code Academy"
}
```

## Usage Examples

### Basic Setup

```python
from lumen.data_init import initialize_content_store

# Load and initialize
manager = initialize_content_store()

# Get statistics
stats = manager.get_stats()
print(f"Loaded {stats['total_items']} items")
```

### Building Recommendations

```python
from lumen.data import ContentDataManager
from lumen.models import DifficultyLevel, ContentMood

manager = ContentDataManager()
manager.load_from_json(Path("lumen/data/sample_content.json"))

# Find content matching user state
user_is_fatigued = True
user_wants_to_learn = True

if user_is_fatigued:
    # Get calming content, low cognitive load
    candidates = manager.get_by_mood(ContentMood.CALMING)
    candidates = [c for c in candidates if c.cognitive_load < 0.4]
else:
    # Get educational content for learning
    candidates = manager.get_by_category("Programming")
    candidates = [c for c in candidates if c.difficulty == DifficultyLevel.BEGINNER]

# Recommend top 3
for content in candidates[:3]:
    print(f"- {content.title}")
```

### Extending with Custom Data

```python
# Create custom content
custom_content = ContentMetadata(
    id="custom_001",
    title="My Tutorial",
    description="...",
    content_type=ContentType.TUTORIAL,
    category="Python",
    mood=ContentMood.EDUCATIONAL,
    difficulty=DifficultyLevel.INTERMEDIATE,
    url="https://example.com/tutorial",
    tags=["python", "web-dev"],
    cognitive_load=0.5,
    engagement_score=0.7,
)

# Add to manager
manager.content_store[custom_content.id] = custom_content
manager._rebuild_indices()
```

## Data Statistics (Current Dataset)

```
Total Items: 10
Categories: 9
  - Programming
  - Machine Learning
  - Deep Learning
  - Documentary
  - Web Development
  - Wellness
  - AI & Technology
  - Sci-Fi
  - Self-Help

Difficulty Distribution:
  - Beginner: 5 items
  - Intermediate: 3 items
  - Advanced: 2 items
  - Expert: 0 items

Mood Distribution:
  - Educational: 5 items
  - Inspiring: 2 items
  - Intense: 2 items
  - Calming: 1 item

Content Types:
  - Video: 4
  - Movie: 2
  - Article: 1
  - Tutorial: 1
  - Podcast: 1
  - Book: 1
```

## Adding External Datasets

To add more content:

1. **Create new JSON file** with ContentMetadata structure
2. **Load it:**
   ```python
   new_contents = manager.load_from_json(Path("data/new_content.json"))
   ```
3. **Existing content is preserved** - data manager merges all loaded content

**Example format for new dataset:**
```json
[
  {
    "id": "ext_001",
    "title": "...",
    "content_type": "video",
    "category": "Your Category",
    ...
  }
]
```

## Testing

Run the test suite:
```bash
cd /Users/nikhil/Desktop/lumen
/Users/nikhil/Desktop/lumen/.venv/bin/python test_data.py
```

Tests verify:
- ✓ Data loading from JSON
- ✓ Data validation and cleaning
- ✓ Indexing and search
- ✓ Filtering by category/difficulty/mood
- ✓ Statistics generation
- ✓ Export functionality

## Integration with Other Lumen Modules

### Bio-Sensor → Data Layer
```python
# Bio-sensor produces behavior signals
signal = UserBehaviorSignal(
    scroll_velocity=2.5,
    click_delay=150,
    session_duration=600,
    content_id="vid_001"
)

# Data layer tracks interaction history
user.interaction_history.append(signal)
manager.content_store["vid_001"].engagement_score  # Use for metrics
```

### Digital Twin → Data Layer
```python
# Digital twin reads content metadata to assess cognitive fit
content = manager.get_by_id("vid_001")
fit_score = 1 - (content.cognitive_load * user.cognitive_state.fatigue_level)
```

### Reality Tuner → Data Layer
```python
# Reality tuner ranks all content in database
candidates = manager.get_all()
ranked = reality_tuner.rank(candidates, user)
```

### Chameleon UI → Data Layer
```python
# UI pulls metadata to determine styling
content = manager.get_by_id("mov_001")
theme = chameleon.select_theme(content.mood, user.cognitive_state)
```

## Next Steps

1. ✅ Data models and cleaning complete
2. ⏳ Integrate with Bio-Sensor Engine for behavior tracking
3. ⏳ Connect to Digital Twin for cognitive state updates
4. ⏳ Feed into Reality Tuner for recommendation ranking
5. ⏳ Display in Chameleon UI with theme adaptation

---

**Status:** Data layer complete and tested ✅
**Total Content Items:** 10 (ready for expansion)
**Data Format:** JSON + CSV support
