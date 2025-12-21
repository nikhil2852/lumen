"""
Data initialization and preparation script.
Loads sample content and prepares the content store for recommendations.
"""

from pathlib import Path
from lumen.data import ContentDataManager
from lumen.models import ContentMetadata


def initialize_content_store() -> ContentDataManager:
    """
    Load and prepare the content dataset.
    
    Returns:
        ContentDataManager: Initialized content manager with loaded data
    """
    manager = ContentDataManager()
    
    # Load sample content
    data_file = Path(__file__).parent / "data" / "sample_content.json"
    
    if data_file.exists():
        print(f"Loading content from {data_file}...")
        try:
            contents = manager.load_from_json(data_file)
            print(f"✓ Loaded {len(contents)} content items")
            
            # Print statistics
            stats = manager.get_stats()
            print("\n📊 Content Statistics:")
            print(f"  Total items: {stats.get('total_items', 0)}")
            print(f"  Categories: {', '.join(stats.get('categories', []))}")
            
            if 'difficulty_distribution' in stats:
                print("\n  Difficulty Distribution:")
                for diff, count in stats['difficulty_distribution'].items():
                    print(f"    {diff.value}: {count}")
            
            if 'mood_distribution' in stats:
                print("\n  Mood Distribution:")
                for mood, count in stats['mood_distribution'].items():
                    if count > 0:
                        print(f"    {mood.value}: {count}")
        except Exception as e:
            print(f"⚠ Error loading sample content: {e}")
            print("Starting with empty content manager.")
    else:
        print(f"ℹ️  No sample content found at {data_file}")
        print("Starting with empty content manager. User can add content via sidebar.")
    
    return manager


def get_content_by_id(manager: ContentDataManager, content_id: str) -> ContentMetadata:
    """Get a specific content item by ID"""
    all_content = manager.get_all()
    for content in all_content:
        if content.id == content_id:
            return content
    return None


def print_content_summary(manager: ContentDataManager):
    """Print a human-readable summary of content"""
    all_content = manager.get_all()
    
    print("\n" + "="*80)
    print("CONTENT LIBRARY SUMMARY")
    print("="*80)
    
    for content in all_content:
        print(f"\n📍 {content.title}")
        print(f"   ID: {content.id}")
        print(f"   Type: {content.content_type.value.upper()}")
        print(f"   Category: {content.category}")
        print(f"   Difficulty: {content.difficulty.value}")
        print(f"   Mood: {content.mood.value}")
        if content.duration_minutes:
            print(f"   Duration: {content.duration_minutes} min")
        print(f"   Cognitive Load: {content.cognitive_load:.1%}")
        print(f"   Quality: {content.quality_rating}/5.0" if content.quality_rating else "")
        print(f"   Tags: {', '.join(content.tags)}")


if __name__ == "__main__":
    manager = initialize_content_store()
    print_content_summary(manager)
