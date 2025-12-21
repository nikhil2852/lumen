#!/usr/bin/env python3
"""
ChromaDB Inspector - View and explore data stored in ChromaDB
"""

import os
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

from pathlib import Path
from lumen.content_sync import ContentSyncPipeline
import json


def print_header(title):
    """Print formatted header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")


def inspect_all_content(pipeline):
    """Show all content in database"""
    print_header("ALL CONTENT IN CHROMADB")
    
    all_content = pipeline.chroma.get_all()
    
    if not all_content:
        print("📭 No content in database")
        return
    
    print(f"Total items: {len(all_content)}\n")
    
    for idx, content in enumerate(all_content, 1):
        print(f"{idx}. {content.title}")
        print(f"   ID: {content.id}")
        print(f"   Type: {content.content_type.value}")
        print(f"   Category: {content.category}")
        print(f"   Difficulty: {content.difficulty.value}")
        print(f"   Mood: {content.mood.value}")
        print(f"   URL: {content.url}")
        if content.duration_minutes:
            print(f"   Duration: {content.duration_minutes} min")
        print(f"   Creator: {content.creator}")
        print(f"   Cognitive Load: {content.cognitive_load:.1%}")
        print(f"   Engagement Score: {content.engagement_score:.1%}")
        print()


def inspect_by_category(pipeline):
    """Show content by category"""
    print_header("CONTENT BY CATEGORY")
    
    categories = pipeline.list_categories()
    
    if not categories:
        print("📭 No categories found")
        return
    
    for category in categories:
        items = pipeline.chroma.get_by_category(category)
        print(f"\n📁 {category} ({len(items)} items)")
        for item in items:
            print(f"   • {item.title}")


def inspect_by_difficulty(pipeline):
    """Show content by difficulty"""
    print_header("CONTENT BY DIFFICULTY")
    
    difficulties = ["beginner", "intermediate", "advanced", "expert"]
    
    for diff in difficulties:
        items = pipeline.chroma.search_by_filters(difficulty=diff)
        if items:
            print(f"\n🎯 {diff.upper()} ({len(items)} items)")
            for item in items:
                print(f"   • {item.title}")


def inspect_by_mood(pipeline):
    """Show content by mood"""
    print_header("CONTENT BY MOOD")
    
    moods = ["educational", "inspiring", "calming", "intense", "entertaining", "humorous"]
    
    for mood in moods:
        items = pipeline.chroma.search_by_filters(mood=mood)
        if items:
            print(f"\n😊 {mood.upper()} ({len(items)} items)")
            for item in items:
                print(f"   • {item.title}")


def inspect_single_content(pipeline, content_id):
    """Show detailed info about a single content"""
    print_header(f"DETAILED VIEW: {content_id}")
    
    content = pipeline.chroma.get_by_id(content_id)
    
    if not content:
        print(f"❌ Content not found: {content_id}")
        return
    
    print(f"Title: {content.title}")
    print(f"ID: {content.id}")
    print(f"Description: {content.description}")
    print(f"\n📊 METADATA:")
    print(f"  Content Type: {content.content_type.value}")
    print(f"  Category: {content.category}")
    print(f"  Subcategories: {', '.join(content.subcategories) if content.subcategories else 'None'}")
    print(f"  Difficulty: {content.difficulty.value}")
    print(f"  Mood: {content.mood.value}")
    
    print(f"\n⏱️ DURATION & CREATION:")
    if content.duration_minutes:
        print(f"  Duration: {content.duration_minutes} minutes")
    print(f"  Created: {content.created_at}")
    print(f"  Updated: {content.updated_at}")
    
    print(f"\n👤 CREATOR & SOURCE:")
    print(f"  Creator: {content.creator}")
    print(f"  URL: {content.url}")
    if content.thumbnail_url:
        print(f"  Thumbnail: {content.thumbnail_url}")
    
    print(f"\n🏷️ TAGS:")
    if content.tags:
        for tag in content.tags:
            print(f"  • {tag}")
    else:
        print("  (none)")
    
    print(f"\n📚 LEARNING OBJECTIVES:")
    if content.learning_objectives:
        for obj in content.learning_objectives:
            print(f"  • {obj}")
    else:
        print("  (none)")
    
    print(f"\n📈 SCORES:")
    print(f"  Engagement Score: {content.engagement_score:.1%}")
    print(f"  Cognitive Load: {content.cognitive_load:.1%}")
    if content.quality_rating:
        print(f"  Quality Rating: {content.quality_rating:.1f}/5.0")
    
    print(f"\n💾 ADDITIONAL METADATA:")
    if content.metadata:
        for key, value in content.metadata.items():
            if isinstance(value, (str, int, float, bool)):
                print(f"  {key}: {value}")


def search_and_show(pipeline, query, limit=5):
    """Search and display results"""
    print_header(f"SEARCH RESULTS FOR: '{query}'")
    
    results = pipeline.search(query, limit=limit)
    
    if not results:
        print(f"❌ No results found for: {query}")
        return
    
    print(f"Found {len(results)} results:\n")
    
    for idx, result in enumerate(results, 1):
        content = result['content']
        score = result['score']
        
        print(f"{idx}. {content.title}")
        print(f"   Match Score: {score*100:.1f}%")
        print(f"   Category: {content.category}")
        print(f"   Difficulty: {content.difficulty.value}")
        print(f"   Mood: {content.mood.value}")
        print()


def show_statistics(pipeline):
    """Show database statistics"""
    print_header("DATABASE STATISTICS")
    
    stats = pipeline.get_stats()
    
    print(f"Total Items: {stats['total_items']}")
    print(f"Collection Count: {stats['collection_count']}")
    
    if stats['categories']:
        print(f"\n📁 Categories ({len(stats['categories'])} total):")
        for cat, count in sorted(stats['categories'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {cat}: {count}")
    
    if stats['difficulties']:
        print(f"\n🎯 Difficulties:")
        for diff, count in sorted(stats['difficulties'].items()):
            print(f"  {diff}: {count}")
    
    if stats['moods']:
        print(f"\n😊 Moods:")
        for mood, count in sorted(stats['moods'].items()):
            print(f"  {mood}: {count}")


def export_to_json(pipeline, output_file):
    """Export all content to JSON"""
    print_header(f"EXPORTING TO JSON: {output_file}")
    
    all_content = pipeline.chroma.get_all()
    
    data = []
    for content in all_content:
        data.append(content.model_dump(mode='json'))
    
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    
    print(f"✅ Exported {len(data)} items to {output_file}")


def export_to_csv(pipeline, output_file):
    """Export all content to CSV"""
    print_header(f"EXPORTING TO CSV: {output_file}")
    
    import csv
    
    all_content = pipeline.chroma.get_all()
    
    if not all_content:
        print("❌ No content to export")
        return
    
    # Get all unique keys
    all_keys = set()
    for content in all_content:
        all_keys.update(content.model_dump().keys())
    
    fieldnames = sorted(list(all_keys))
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for content in all_content:
            row = content.model_dump()
            # Convert complex types to strings
            for key in row:
                if isinstance(row[key], list):
                    row[key] = ', '.join(str(item) for item in row[key])
                elif isinstance(row[key], dict):
                    row[key] = json.dumps(row[key])
            writer.writerow(row)
    
    print(f"✅ Exported {len(all_content)} items to {output_file}")


def interactive_menu(pipeline):
    """Interactive menu for exploring data"""
    while True:
        print("\n" + "="*80)
        print("  CHROMADB INSPECTOR - INTERACTIVE MENU")
        print("="*80)
        print("\n1. Show all content")
        print("2. Show content by category")
        print("3. Show content by difficulty")
        print("4. Show content by mood")
        print("5. Search content")
        print("6. Show detailed content info")
        print("7. Show statistics")
        print("8. Export to JSON")
        print("9. Export to CSV")
        print("0. Exit")
        print()
        
        choice = input("Choose option (0-9): ").strip()
        
        if choice == "1":
            inspect_all_content(pipeline)
        elif choice == "2":
            inspect_by_category(pipeline)
        elif choice == "3":
            inspect_by_difficulty(pipeline)
        elif choice == "4":
            inspect_by_mood(pipeline)
        elif choice == "5":
            query = input("\nEnter search query: ").strip()
            if query:
                search_and_show(pipeline, query)
        elif choice == "6":
            content_id = input("\nEnter content ID: ").strip()
            if content_id:
                inspect_single_content(pipeline, content_id)
        elif choice == "7":
            show_statistics(pipeline)
        elif choice == "8":
            output_file = input("Enter output filename (default: chroma_export.json): ").strip()
            if not output_file:
                output_file = "chroma_export.json"
            export_to_json(pipeline, output_file)
        elif choice == "9":
            output_file = input("Enter output filename (default: chroma_export.csv): ").strip()
            if not output_file:
                output_file = "chroma_export.csv"
            export_to_csv(pipeline, output_file)
        elif choice == "0":
            print("\n👋 Goodbye!")
            break
        else:
            print("\n❌ Invalid choice, please try again")
        
        input("\nPress Enter to continue...")


def main():
    """Main entry point"""
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*20 + "CHROMADB INSPECTOR FOR LUMEN" + " "*30 + "║")
    print("╚" + "="*78 + "╝")
    
    # Initialize pipeline and sync local content if needed
    print("\n🔄 Initializing ChromaDB...")
    pipeline = ContentSyncPipeline()
    
    # Check if database is empty
    all_content = pipeline.chroma.get_all()
    
    if not all_content:
        print("\n📭 ChromaDB is empty. Syncing local sample content...")
        pipeline.sync_local_content()
    
    # Show statistics
    show_statistics(pipeline)
    
    # Start interactive menu
    interactive_menu(pipeline)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Inspector closed by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
