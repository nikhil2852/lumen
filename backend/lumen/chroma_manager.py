"""
ChromaDB integration for semantic search and vector storage of content.
Uses sentence-transformers for embeddings.
"""

from typing import List, Dict, Optional, Any
from pathlib import Path
import json
from datetime import datetime

try:
    import chromadb
    from chromadb.config import Settings

    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    print("ChromaDB not installed. Install with: pip install chromadb")

from sentence_transformers import SentenceTransformer
from lumen.models import ContentMetadata


class ChromaDBManager:
    """Manage content storage and semantic search using ChromaDB"""

    def __init__(
        self,
        persist_dir: Optional[Path] = None,
        embedding_model: str = "all-MiniLM-L6-v2",
    ):
        """
        Initialize ChromaDB manager.

        Args:
            persist_dir: Directory for persistent storage. If None, uses in-memory.
            embedding_model: Sentence-transformers model for embeddings
        """
        if not CHROMA_AVAILABLE:
            raise ImportError("ChromaDB not installed")

        if persist_dir is None:
            persist_dir = Path.home() / ".lumen" / "chroma"

        self.persist_dir = persist_dir
        self.persist_dir.mkdir(parents=True, exist_ok=True)

        # Initialize ChromaDB client
        if chromadb is None:
            raise ImportError("ChromaDB not properly imported")

        self.client = chromadb.PersistentClient(
            path=str(self.persist_dir),
        )

        # Initialize embedding model (Force CPU to avoid MPS meta tensor errors)
        self.embedding_model = SentenceTransformer(embedding_model, device="cpu")

        # Get or create collections
        self.content_collection = self.client.get_or_create_collection(
            name="content", metadata={"hnsw:space": "cosine"}
        )

        self.metadata_cache: Dict[str, ContentMetadata] = {}
        self.cache_file = self.persist_dir / "metadata_cache.json"
        self.load_cache(self.cache_file)

    # ========================================================================
    # ADD/STORE CONTENT
    # ========================================================================

    def add_content(self, content: ContentMetadata) -> bool:
        """
        Add a single content item to the database.

        Args:
            content: ContentMetadata object

        Returns:
            True if successful
        """
        try:
            # Create embedding from content description and title
            text_to_embed = (
                f"{content.title} {content.description} {' '.join(content.tags)}"
            )
            embedding = self.embedding_model.encode(text_to_embed).tolist()

            # Prepare metadata
            metadata = {
                "content_type": content.content_type.value,
                "category": content.category,
                "difficulty": content.difficulty.value,
                "mood": content.mood.value,
                "cognitive_load": content.cognitive_load,
                "engagement_score": content.engagement_score,
                "creator": content.creator or "Unknown",
            }

            # Add to collection
            self.content_collection.add(
                ids=[content.id],
                embeddings=[embedding],
                documents=[content.title],
                metadatas=[metadata],
            )

            # Cache metadata
            self.metadata_cache[content.id] = content
            self.save_cache(self.cache_file)

            return True

        except Exception as e:
            print(f"Error adding content {content.id}: {e}")
            return False

    def add_batch(self, contents: List[ContentMetadata]) -> int:
        """
        Add multiple content items.

        Args:
            contents: List of ContentMetadata objects

        Returns:
            Number of items successfully added
        """
        added = 0
        for content in contents:
            # We skip internal save in add_content for batch efficiency?
            # Actually, add_content calls save_cache every time which is slow but safe.
            # To optimize, we could disable auto-save in add_content or just save once here.
            # Implement batch insertion for better performance
            # Collect all items and add in bulk
            all_documents = []
            all_metadatas = []
            all_ids = []

            for content in contents:
                doc = content.content or ""
                metadata = content.metadata or {}
                content_id = str(content.id)

                all_documents.append(doc)
                all_metadatas.append(metadata)
                all_ids.append(content_id)

            # Bulk insert to ChromaDB
            if all_documents:
                self.content_collection.add(
                    documents=all_documents, metadatas=all_metadatas, ids=all_ids
                )
                added = len(contents)
                print(f"✓ Bulk added {added} items to ChromaDB")

            # Let's just modify the loop to call add_content normally.
            # Performance isn't critical for this demo.
            if self.add_content(content):
                added += 1

        print(f"✓ Added {added}/{len(contents)} items to ChromaDB")
        return added

    # ========================================================================
    # SEARCH
    # ========================================================================

    def search_semantic(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Semantic search using vector similarity.

        Args:
            query: Search query text
            limit: Maximum results to return

        Returns:
            List of matching content with scores
        """
        try:
            # Embed query
            query_embedding = self.embedding_model.encode(query).tolist()

            # Search in collection
            results = self.content_collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
            )

            # Format results
            formatted = []
            for i in range(len(results["ids"][0])):
                content_id = results["ids"][0][i]
                distance = results["distances"][0][i] if results["distances"] else 0

                content = self.metadata_cache.get(content_id)
                if content:
                    formatted.append(
                        {
                            "content": content,
                            "score": 1 - distance,  # Convert distance to similarity
                            "metadata": results["metadatas"][0][i]
                            if results["metadatas"]
                            else {},
                        }
                    )

            return formatted

        except Exception as e:
            print(f"Error in semantic search: {e}")
            return []

    def search_by_filters(
        self,
        category: Optional[str] = None,
        difficulty: Optional[str] = None,
        mood: Optional[str] = None,
        limit: int = 20,
    ) -> List[ContentMetadata]:
        """
        Filter-based search.

        Args:
            category: Filter by category
            difficulty: Filter by difficulty
            mood: Filter by mood
            limit: Maximum results

        Returns:
            List of matching ContentMetadata
        """
        try:
            where_clause = {}

            if category:
                where_clause["category"] = category
            if difficulty:
                where_clause["difficulty"] = difficulty
            if mood:
                where_clause["mood"] = mood

            results = self.content_collection.get(
                where=where_clause if where_clause else None,
                limit=limit,
            )

            formatted = []
            for content_id in results["ids"]:
                content = self.metadata_cache.get(content_id)
                if content:
                    formatted.append(content)

            return formatted

        except Exception as e:
            print(f"Error in filter search: {e}")
            return []

    def search_hybrid(
        self,
        query: str,
        category: Optional[str] = None,
        difficulty: Optional[str] = None,
        mood: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Hybrid search combining semantic + filters.

        Args:
            query: Search query
            category: Filter by category
            difficulty: Filter by difficulty
            mood: Filter by mood
            limit: Maximum results

        Returns:
            List of results with scores
        """
        # Get semantic results
        semantic_results = self.search_semantic(query, limit=limit * 2)

        # Apply filters
        filtered = []
        for result in semantic_results:
            content = result["content"]

            if category and content.category != category:
                continue
            if difficulty and content.difficulty.value != difficulty:
                continue
            if mood and content.mood.value != mood:
                continue

            filtered.append(result)

        return filtered[:limit]

    # ========================================================================
    # RETRIEVAL
    # ========================================================================

    def get_by_id(self, content_id: str) -> Optional[ContentMetadata]:
        """Get content by ID"""
        return self.metadata_cache.get(content_id)

    def get_all(self) -> List[ContentMetadata]:
        """Get all content"""
        return list(self.metadata_cache.values())

    def get_by_category(self, category: str) -> List[ContentMetadata]:
        """Get all content in a category"""
        return [c for c in self.metadata_cache.values() if c.category == category]

    # ========================================================================
    # STATS & INFO
    # ========================================================================

    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        all_content = self.get_all()

        categories = {}
        difficulties = {}
        moods = {}

        for content in all_content:
            categories[content.category] = categories.get(content.category, 0) + 1
            difficulties[content.difficulty.value] = (
                difficulties.get(content.difficulty.value, 0) + 1
            )
            moods[content.mood.value] = moods.get(content.mood.value, 0) + 1

        return {
            "total_items": len(all_content),
            "categories": categories,
            "difficulties": difficulties,
            "moods": moods,
            "collection_count": self.content_collection.count(),
        }

    def list_categories(self) -> List[str]:
        """Get list of all categories"""
        categories = set()
        for content in self.metadata_cache.values():
            categories.add(content.category)
        return sorted(list(categories))

    # ========================================================================
    # PERSISTENCE
    # ========================================================================

    def save_cache(self, file_path: Path):
        """Save metadata cache to file"""
        try:
            data = []
            for content in self.metadata_cache.values():
                data.append(content.model_dump(mode="json"))

            with open(file_path, "w") as f:
                json.dump(data, f, indent=2, default=str)

            print(f"✓ Saved {len(data)} items to {file_path}")
        except Exception as e:
            print(f"Error saving cache: {e}")

    def load_cache(self, file_path: Path):
        """Load metadata cache from file"""
        try:
            if not file_path.exists():
                return 0

            with open(file_path, "r") as f:
                data = json.load(f)

            loaded = 0
            for item in data:
                try:
                    content = ContentMetadata(**item)
                    self.metadata_cache[content.id] = content
                    loaded += 1
                except Exception as e:
                    print(f"Warning: Could not load item: {e}")

            print(f"✓ Loaded {loaded} items from cache")
            return loaded

        except Exception as e:
            print(f"Error loading cache: {e}")
            return 0

    def clear(self):
        """Clear all data"""
        try:
            self.client.delete_collection(name="content")
            self.content_collection = self.client.get_or_create_collection(
                name="content", metadata={"hnsw:space": "cosine"}
            )
            self.metadata_cache.clear()
            print("✓ Cleared ChromaDB")
        except Exception as e:
            print(f"Error clearing database: {e}")
