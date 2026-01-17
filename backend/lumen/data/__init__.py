"""
Data loading and cleaning utilities for content management.
"""

import json
import csv
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime
import uuid

from lumen.models import (
    ContentMetadata,
    ContentType,
    ContentMood,
    DifficultyLevel,
)


class ContentDataManager:
    """Manages loading, cleaning, and storing content metadata"""
    
    def __init__(self, data_dir: Path = None):
        """Initialize with data directory"""
        self.data_dir = data_dir or Path(__file__).parent / "datasets"
        self.data_dir.mkdir(exist_ok=True)
        
        self.content_store: Dict[str, ContentMetadata] = {}
        self._index_by_category: Dict[str, List[str]] = {}
        self._index_by_tags: Dict[str, List[str]] = {}
    
    # ========================================================================
    # DATA LOADING
    # ========================================================================
    
    def load_from_json(self, file_path: Path) -> List[ContentMetadata]:
        """Load content from JSON file"""
        if isinstance(file_path, str):
            file_path = Path(file_path)
            
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # Handle both list and dict formats
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        
        contents = []
        for item in items:
            try:
                content = self._clean_and_validate(item)
                self.content_store[content.id] = content
                contents.append(content)
            except Exception as e:
                print(f"Warning: Could not parse content item: {e}")
                continue
        
        self._rebuild_indices()
        return contents
    
    def load_from_csv(self, file_path: Path) -> List[ContentMetadata]:
        """Load content from CSV file"""
        if isinstance(file_path, str):
            file_path = Path(file_path)
            
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        contents = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    content = self._clean_and_validate(row)
                    self.content_store[content.id] = content
                    contents.append(content)
                except Exception as e:
                    print(f"Warning: Could not parse CSV row: {e}")
                    continue
        
        self._rebuild_indices()
        return contents
    
    # ========================================================================
    # DATA CLEANING
    # ========================================================================
    
    def _clean_and_validate(self, raw_data: Dict[str, Any]) -> ContentMetadata:
        """Clean and validate raw content data"""
        
        # Generate ID if missing
        if 'id' not in raw_data or not raw_data['id']:
            raw_data['id'] = f"content_{uuid.uuid4().hex[:12]}"
        
        # Ensure required fields
        if 'title' not in raw_data:
            raw_data['title'] = "Untitled"
        
        if 'description' not in raw_data:
            raw_data['description'] = ""
        
        if 'url' not in raw_data:
            raw_data['url'] = ""
        
        # Normalize content type
        content_type = raw_data.get('content_type', 'video').lower()
        try:
            raw_data['content_type'] = ContentType(content_type)
        except ValueError:
            raw_data['content_type'] = ContentType.VIDEO
        
        # Normalize category
        raw_data['category'] = str(raw_data.get('category', 'General')).strip()
        
        # Parse subcategories
        if 'subcategories' in raw_data and isinstance(raw_data['subcategories'], str):
            raw_data['subcategories'] = [s.strip() for s in raw_data['subcategories'].split(',')]
        
        # Normalize mood
        mood = raw_data.get('mood', 'educational').lower()
        try:
            raw_data['mood'] = ContentMood(mood)
        except ValueError:
            raw_data['mood'] = ContentMood.EDUCATIONAL
        
        # Normalize difficulty
        difficulty = raw_data.get('difficulty', 'intermediate').lower()
        try:
            raw_data['difficulty'] = DifficultyLevel(difficulty)
        except ValueError:
            raw_data['difficulty'] = DifficultyLevel.INTERMEDIATE
        
        # Parse duration (handle string or int)
        if 'duration_minutes' in raw_data:
            try:
                raw_data['duration_minutes'] = int(raw_data['duration_minutes'])
            except (ValueError, TypeError):
                raw_data['duration_minutes'] = None
        
        # Parse tags
        if 'tags' in raw_data and isinstance(raw_data['tags'], str):
            raw_data['tags'] = [t.strip() for t in raw_data['tags'].split(',')]
        
        # Parse learning objectives
        if 'learning_objectives' in raw_data and isinstance(raw_data['learning_objectives'], str):
            raw_data['learning_objectives'] = [
                obj.strip() for obj in raw_data['learning_objectives'].split(';')
            ]
        
        # Parse scores (0-1 range)
        for score_field in ['engagement_score', 'cognitive_load']:
            if score_field in raw_data:
                try:
                    score = float(raw_data[score_field])
                    raw_data[score_field] = max(0.0, min(1.0, score))
                except (ValueError, TypeError):
                    raw_data[score_field] = 0.5
        
        # Parse quality rating (0-5)
        if 'quality_rating' in raw_data:
            try:
                rating = float(raw_data['quality_rating'])
                raw_data['quality_rating'] = max(0.0, min(5.0, rating))
            except (ValueError, TypeError):
                raw_data['quality_rating'] = None
        
        return ContentMetadata(**raw_data)
    
    # ========================================================================
    # INDEXING & SEARCH
    # ========================================================================
    
    def _rebuild_indices(self):
        """Rebuild search indices"""
        self._index_by_category.clear()
        self._index_by_tags.clear()
        
        for content_id, content in self.content_store.items():
            # Index by category
            cat = content.category
            if cat not in self._index_by_category:
                self._index_by_category[cat] = []
            self._index_by_category[cat].append(content_id)
            
            # Index by tags
            for tag in content.tags:
                if tag not in self._index_by_tags:
                    self._index_by_tags[tag] = []
                self._index_by_tags[tag].append(content_id)
    
    def get_by_category(self, category: str) -> List[ContentMetadata]:
        """Get all content in a category"""
        ids = self._index_by_category.get(category, [])
        return [self.content_store[cid] for cid in ids]
    
    def get_by_tag(self, tag: str) -> List[ContentMetadata]:
        """Get all content with a tag"""
        ids = self._index_by_tags.get(tag, [])
        return [self.content_store[cid] for cid in ids]
    
    def get_by_difficulty(self, difficulty: DifficultyLevel) -> List[ContentMetadata]:
        """Get all content at a difficulty level"""
        return [c for c in self.content_store.values() if c.difficulty == difficulty]
    
    def get_by_mood(self, mood: ContentMood) -> List[ContentMetadata]:
        """Get all content with a mood"""
        return [c for c in self.content_store.values() if c.mood == mood]
    
    def search(self, query: str) -> List[ContentMetadata]:
        """Simple text search in title and description"""
        query_lower = query.lower()
        results = []
        for content in self.content_store.values():
            if (query_lower in content.title.lower() or 
                query_lower in content.description.lower() or
                any(query_lower in tag.lower() for tag in content.tags)):
                results.append(content)
        return results
    
    # ========================================================================
    # DATA EXPORT
    # ========================================================================
    
    def export_to_json(self, file_path: Path):
        """Export all content to JSON"""
        data = [c.model_dump(mode='json') for c in self.content_store.values()]
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
    
    def export_to_csv(self, file_path: Path):
        """Export all content to CSV"""
        if not self.content_store:
            return
        
        # Get all unique keys from all items
        all_keys = set()
        for content in self.content_store.values():
            all_keys.update(content.model_dump().keys())
        
        fieldnames = sorted(list(all_keys))
        
        with open(file_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for content in self.content_store.values():
                row = content.model_dump()
                # Convert lists to comma-separated strings
                for key in row:
                    if isinstance(row[key], list):
                        row[key] = ', '.join(str(item) for item in row[key])
                    elif isinstance(row[key], dict):
                        row[key] = json.dumps(row[key])
                writer.writerow(row)
    
    # ========================================================================
    # STATISTICS
    # ========================================================================
    
    def get_stats(self) -> Dict[str, Any]:
        """Get dataset statistics"""
        contents = list(self.content_store.values())
        
        if not contents:
            return {"total_items": 0}
        
        return {
            "total_items": len(contents),
            "categories": list(self._index_by_category.keys()),
            "avg_duration": sum(c.duration_minutes or 0 for c in contents) / len(contents),
            "difficulty_distribution": {
                diff: len(self.get_by_difficulty(diff))
                for diff in DifficultyLevel
            },
            "mood_distribution": {
                mood: len(self.get_by_mood(mood))
                for mood in ContentMood
            },
        }
    
    def get_all(self) -> List[ContentMetadata]:
        """Get all content"""
        return list(self.content_store.values())
