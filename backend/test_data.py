"""
Quick test script to verify data loading and cleaning works correctly.
Run with: python -m pytest test_data.py -v
"""

from pathlib import Path
from lumen.data import ContentDataManager
from lumen.models import ContentType, ContentMood, DifficultyLevel


def test_load_sample_data():
    """Test loading sample content from JSON"""
    manager = ContentDataManager()
    data_file = Path(__file__).parent / "lumen" / "data" / "sample_content.json"
    
    contents = manager.load_from_json(data_file)
    assert len(contents) > 0, "Should load at least one content item"
    print(f"✓ Loaded {len(contents)} content items")


def test_data_validation():
    """Test that loaded data is properly validated"""
    manager = ContentDataManager()
    data_file = Path(__file__).parent / "lumen" / "data" / "sample_content.json"
    
    contents = manager.load_from_json(data_file)
    
    # Check all items have required fields
    for content in contents:
        assert content.id, "Content must have an ID"
        assert content.title, "Content must have a title"
        assert content.content_type in ContentType, "Content type must be valid"
        assert 0 <= content.cognitive_load <= 1, "Cognitive load must be 0-1"
        assert 0 <= content.engagement_score <= 1, "Engagement score must be 0-1"
    
    print(f"✓ All {len(contents)} items passed validation")


def test_indexing():
    """Test that content is properly indexed for search"""
    manager = ContentDataManager()
    data_file = Path(__file__).parent / "lumen" / "data" / "sample_content.json"
    
    manager.load_from_json(data_file)
    
    # Test category index
    categories = manager._index_by_category.keys()
    assert len(categories) > 0, "Should have categories indexed"
    print(f"✓ Categories indexed: {', '.join(categories)}")
    
    # Test tag index
    tags = manager._index_by_tags.keys()
    assert len(tags) > 0, "Should have tags indexed"
    print(f"✓ Tags indexed: {len(tags)} unique tags")


def test_search_functionality():
    """Test search and filtering"""
    manager = ContentDataManager()
    data_file = Path(__file__).parent / "lumen" / "data" / "sample_content.json"
    
    manager.load_from_json(data_file)
    
    # Test text search
    results = manager.search("Python")
    assert len(results) > 0, "Should find Python content"
    print(f"✓ Found {len(results)} results for 'Python'")
    
    # Test difficulty filtering
    beginners = manager.get_by_difficulty(DifficultyLevel.BEGINNER)
    assert len(beginners) > 0, "Should have beginner content"
    print(f"✓ Found {len(beginners)} beginner items")
    
    # Test mood filtering
    calming = manager.get_by_mood(ContentMood.CALMING)
    assert len(calming) > 0, "Should have calming content"
    print(f"✓ Found {len(calming)} calming items")


def test_statistics():
    """Test statistics generation"""
    manager = ContentDataManager()
    data_file = Path(__file__).parent / "lumen" / "data" / "sample_content.json"
    
    manager.load_from_json(data_file)
    stats = manager.get_stats()
    
    assert stats['total_items'] > 0, "Should have total items count"
    assert len(stats['categories']) > 0, "Should have categories"
    print(f"✓ Statistics calculated: {stats['total_items']} items in {len(stats['categories'])} categories")


def test_export():
    """Test exporting data"""
    import tempfile
    import json
    
    manager = ContentDataManager()
    data_file = Path(__file__).parent / "lumen" / "data" / "sample_content.json"
    
    manager.load_from_json(data_file)
    
    # Test JSON export
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
        export_path = Path(f.name)
    
    manager.export_to_json(export_path)
    assert export_path.exists(), "Exported JSON file should exist"
    
    # Verify exported data is valid JSON
    with open(export_path) as f:
        data = json.load(f)
    assert len(data) == len(manager.get_all()), "Exported data should match original"
    print(f"✓ Exported {len(data)} items to JSON")
    
    export_path.unlink()  # Cleanup


if __name__ == "__main__":
    print("\n" + "="*70)
    print("LUMEN DATA LAYER TEST SUITE")
    print("="*70 + "\n")
    
    test_load_sample_data()
    test_data_validation()
    test_indexing()
    test_search_functionality()
    test_statistics()
    test_export()
    
    print("\n" + "="*70)
    print("✅ ALL TESTS PASSED!")
    print("="*70 + "\n")
