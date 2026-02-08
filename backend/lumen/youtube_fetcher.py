"""
YouTube data fetcher - Extract video metadata, transcripts, and content information.
Supports both full videos and YouTube Shorts.
"""

import re
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path

try:
    import yt_dlp
    from youtube_transcript_api import YouTubeTranscriptApi

    YOUTUBE_AVAILABLE = True
except ImportError:
    YOUTUBE_AVAILABLE = False
    print(
        "⚠ YouTube dependencies not installed. Install with: pip install yt-dlp youtube-transcript-api"
    )

from lumen.models import ContentMetadata, ContentType, ContentMood, DifficultyLevel


class YouTubeContentFetcher:
    """Fetch and parse YouTube video/shorts metadata"""

    # Mood inference keywords
    MOOD_KEYWORDS = {
        ContentMood.EDUCATIONAL: [
            "tutorial",
            "learn",
            "course",
            "lesson",
            "education",
            "how to",
            "guide",
            "training",
        ],
        ContentMood.INSPIRING: [
            "motivation",
            "inspire",
            "success",
            "story",
            "biography",
            "ted talk",
            "interview",
        ],
        ContentMood.ENTERTAINING: [
            "funny",
            "comedy",
            "meme",
            "reaction",
            "vlog",
            "entertainment",
            "fun",
        ],
        ContentMood.CALMING: [
            "meditation",
            "relaxation",
            "chill",
            "lofi",
            "sleep",
            "asmr",
            "calm",
        ],
        ContentMood.INTENSE: [
            "action",
            "thriller",
            "horror",
            "intense",
            "dramatic",
            "explosive",
        ],
        ContentMood.HUMOROUS: ["comedy", "funny", "laugh", "joke", "parody", "satire"],
    }

    # Difficulty inference keywords
    DIFFICULTY_KEYWORDS = {
        DifficultyLevel.BEGINNER: [
            "beginner",
            "intro",
            "basics",
            "start",
            "simple",
            "easy",
            "fundamentals",
        ],
        DifficultyLevel.INTERMEDIATE: [
            "intermediate",
            "next level",
            "advanced basics",
            "continued",
        ],
        DifficultyLevel.ADVANCED: [
            "advanced",
            "expert",
            "mastery",
            "professional",
            "deep dive",
            "architecture",
        ],
        DifficultyLevel.EXPERT: [
            "expert only",
            "research",
            "phd",
            "paper",
            "cutting edge",
        ],
    }

    def __init__(self):
        """Initialize YouTube fetcher"""
        if not YOUTUBE_AVAILABLE:
            raise ImportError("YouTube dependencies not installed")

        self.ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": "in_playlist",
        }

        # Initialize Zero-Shot Classification Pipeline
        print("🚀 Loading AI Classification Model (this may take a moment)...")
        try:
            from transformers import pipeline

            # Force CPU (device=-1) to prevent MPS errors
            self.classifier = pipeline(
                "zero-shot-classification",
                model="valhalla/distilbart-mnli-12-3",
                device=-1,
            )
            self.ai_enabled = True
            print("✅ AI Model Loaded")
        except Exception as e:
            print(f"⚠ Could not load AI model: {e}. Falling back to keywords.")
            self.ai_enabled = False

    # ========================================================================
    # VIDEO FETCHING
    # ========================================================================

    def fetch_video_metadata(self, video_url: str) -> Optional[Dict]:
        """
        Fetch metadata for a single YouTube video.

        Args:
            video_url: YouTube video URL or video ID

        Returns:
            Dict with video metadata or None if fetch fails
        """
        try:
            # Extract video ID if full URL is provided
            video_id = self._extract_video_id(video_url)
            if not video_id:
                print(f"Invalid YouTube URL: {video_url}")
                return None

            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(
                    f"https://www.youtube.com/watch?v={video_id}", download=False
                )

            return self._parse_video_info(info)

        except Exception as e:
            print(f"Error fetching video {video_url}: {e}")
            return None

    def fetch_channel_videos(
        self, channel_url: str, max_videos: int = 50
    ) -> List[Dict]:
        """
        Fetch videos from a YouTube channel.

        Args:
            channel_url: YouTube channel URL
            max_videos: Maximum number of videos to fetch

        Returns:
            List of video metadata dicts
        """
        try:
            videos = []
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(channel_url, download=False)

                if "entries" in info:
                    for entry in info["entries"][:max_videos]:
                        if entry:
                            parsed = self._parse_video_info(entry)
                            if parsed:
                                videos.append(parsed)

            return videos

        except Exception as e:
            print(f"Error fetching channel {channel_url}: {e}")
            return []

    def fetch_playlist_videos(
        self, playlist_url: str, max_videos: int = 100
    ) -> List[Dict]:
        """
        Fetch videos from a YouTube playlist.

        Args:
            playlist_url: YouTube playlist URL
            max_videos: Maximum number of videos to fetch

        Returns:
            List of video metadata dicts
        """
        try:
            videos = []
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(playlist_url, download=False)

                if "entries" in info:
                    for entry in info["entries"][:max_videos]:
                        if entry:
                            parsed = self._parse_video_info(entry)
                            if parsed:
                                videos.append(parsed)

            return videos

        except Exception as e:
            print(f"Error fetching playlist {playlist_url}: {e}")
            return []

    def fetch_search_results(self, query: str, max_results: int = 20) -> List[Dict]:
        """
        Search YouTube and fetch video metadata.

        Args:
            query: Search query
            max_results: Maximum results to return

        Returns:
            List of video metadata dicts
        """
        try:
            videos = []
            search_url = f"ytsearch{max_results}:{query}"

            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(search_url, download=False)

                if "entries" in info:
                    for entry in info["entries"]:
                        if entry:
                            parsed = self._parse_video_info(entry)
                            if parsed:
                                videos.append(parsed)

            return videos

        except Exception as e:
            print(f"Error searching YouTube for '{query}': {e}")
            return []

    # ========================================================================
    # PARSING & EXTRACTION
    # ========================================================================

    def _extract_video_id(self, url_or_id: str) -> Optional[str]:
        """Extract video ID from URL or return if already an ID"""
        # If it looks like a video ID
        if re.match(r"^[A-Za-z0-9_-]{11}$", url_or_id):
            return url_or_id

        # Extract from URL
        patterns = [
            r"(?:youtube\.com\/watch\?v=|youtu\.be\/)([A-Za-z0-9_-]{11})",
            r"youtube\.com\/shorts\/([A-Za-z0-9_-]{11})",
        ]

        for pattern in patterns:
            match = re.search(pattern, url_or_id)
            if match:
                return match.group(1)

        return None

    def _parse_video_info(self, info: Dict) -> Optional[Dict]:
        """Parse yt-dlp info dict into our format"""
        try:
            video_id = info.get("id") or info.get("video_id")
            if not video_id:
                return None

            title = info.get("title", "Untitled")
            description = info.get("description", "")
            duration = info.get("duration", 0)

            # Detect if it's a short (< 60 seconds)
            is_short = duration and duration < 60
            content_type = ContentType.VIDEO if not is_short else ContentType.VIDEO

            # Extract metadata with strict type casting
            uploader = str(info.get("uploader", "Unknown"))
            view_count = int(info.get("view_count", 0))
            like_count = int(info.get("like_count", 0))
            upload_date = str(info.get("upload_date", ""))

            # Smart thumbnail extraction
            thumbnail = info.get("thumbnail")
            if not thumbnail and info.get("thumbnails"):
                # Try to get the last (usually highest res) thumbnail
                thumbnail = info["thumbnails"][-1].get("url")

            # Fallback for YouTube specifically
            if not thumbnail:
                thumbnail = f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"

            thumbnail = str(thumbnail)

            # Parse upload date
            try:
                if upload_date:
                    upload_datetime = datetime.strptime(upload_date, "%Y%m%d")
                else:
                    upload_datetime = datetime.utcnow()
            except:
                upload_datetime = datetime.utcnow()

            # Calculate engagement score (0-1)
            engagement_score = min(
                1.0, (view_count + like_count) / max(1, view_count * 100)
            )

            # Infer mood and difficulty from title and description
            # Truncate text for model efficiency
            combined_text = f"{title} {description}"[:512]

            mood = self._infer_mood(combined_text)
            difficulty = self._infer_difficulty(combined_text)

            # Extract category
            category = self._extract_category(description, title)

            # Get transcript for better context
            transcript = self._get_transcript(video_id)

            return {
                "id": f"yt_{video_id}",
                "title": str(title),
                "description": str(description),
                "content_type": ContentType.VIDEO,
                "category": category,
                "mood": mood,
                "difficulty": difficulty,
                "duration_minutes": max(1, duration // 60) if duration else None,
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "thumbnail_url": thumbnail,
                "tags": self._extract_tags(str(title), str(description)),
                "learning_objectives": self._extract_objectives(
                    transcript or str(description)
                ),
                "engagement_score": engagement_score,
                "cognitive_load": self._estimate_cognitive_load(
                    duration, combined_text
                ),
                "quality_rating": self._estimate_quality(view_count, like_count),
                "creator": uploader,
                "metadata": {
                    "video_id": str(video_id),
                    "view_count": view_count,
                    "like_count": like_count,
                    "upload_date": upload_date,
                    "is_short": is_short,
                    "transcript": str(transcript)[:500] if transcript else None,
                },
            }

        except Exception as e:
            print(f"Error parsing video info: {e}")
            return None

    def _count_matches(self, text: str, keywords: List[str]) -> int:
        """Count regex word boundary matches for keywords in text"""
        count = 0
        for kw in keywords:
            # Escape keyword but allow for multi-word phrases
            escaped = re.escape(kw)
            if re.search(r"\b" + escaped + r"\b", text):
                count += 1
        return count

    def _infer_mood(self, text: str) -> ContentMood:
        """Infer content mood from text using AI"""
        if self.ai_enabled:
            try:
                candidate_labels = [m.value for m in ContentMood]
                result = self.classifier(text, candidate_labels)
                # result['labels'][0] is the top prediction
                top_label = result["labels"][0]
                return ContentMood(top_label)
            except Exception as e:
                print(f"⚠ AI Mood inference failed: {e}")
                pass  # Fallback to regex

        # Fallback Regex Logic
        text_lower = text.lower()
        mood_scores = {}
        for mood, keywords in self.MOOD_KEYWORDS.items():
            score = self._count_matches(text_lower, keywords)
            if score > 0:
                mood_scores[mood] = score

        if mood_scores:
            return max(mood_scores, key=mood_scores.get)
        return ContentMood.EDUCATIONAL

    def _infer_difficulty(self, text: str) -> DifficultyLevel:
        """Infer content difficulty from text"""
        # Difficulty is harder for AI without context, keeping regex for now or simple mapping
        # Let's try AI for difficulty too if enabled
        if self.ai_enabled:
            try:
                candidate_labels = [d.value for d in DifficultyLevel]
                result = self.classifier(text, candidate_labels)
                top_label = result["labels"][0]
                return DifficultyLevel(top_label)
            except Exception as e:
                print(f"⚠️ AI difficulty classification failed: {e}")
                # Fall through to heuristic classification

        text_lower = text.lower()
        difficulty_scores = {}
        for difficulty, keywords in self.DIFFICULTY_KEYWORDS.items():
            score = self._count_matches(text_lower, keywords)
            if score > 0:
                difficulty_scores[difficulty] = score

        if difficulty_scores:
            return max(difficulty_scores, key=difficulty_scores.get)
        return DifficultyLevel.INTERMEDIATE

    def _extract_tags(self, title: str, description: str) -> List[str]:
        """Extract relevant tags from title and description"""
        tags = []

        # Look for hashtags
        hashtags = re.findall(r"#(\w+)", title + " " + description)
        tags.extend(hashtags[:10])  # Limit to 10

        # Extract keywords (simple approach)
        words = re.findall(r"\b[a-z]{3,}\b", (title + " " + description).lower())
        common_words = {
            "the",
            "and",
            "for",
            "with",
            "from",
            "that",
            "this",
            "are",
            "was",
            "were",
        }
        tags.extend([w for w in words if w not in common_words and len(tags) < 15])

        return list(dict.fromkeys(tags))[:15]  # Remove duplicates, limit to 15

    def _extract_objectives(self, text: str) -> List[str]:
        """Extract learning objectives from description"""
        objectives = []

        # Look for numbered lists or bullet points
        lines = text.split("\n")
        for line in lines[:5]:  # First 5 lines
            if re.match(r"^[0-9]+\.|\s*[-•*]", line):
                clean = re.sub(r"^[0-9]+\.|\s*[-•*]", "", line).strip()
                if clean and len(clean) < 100:
                    objectives.append(clean)

        # If not found, extract key phrases
        if not objectives:
            phrases = re.findall(
                r"(learn|understand|master|build|create) (?:the |a |to )?([^.!?]+)",
                text,
                re.IGNORECASE,
            )
            objectives = [f"{action} {phrase}" for action, phrase in phrases[:3]]

        return objectives[:5]

    def _estimate_cognitive_load(self, duration: int, text: str) -> float:
        """Estimate cognitive load based on duration and content"""
        # Base on duration: longer videos = higher load
        duration_factor = min(1.0, (duration or 0) / 3600)  # Cap at 1 hour = 1.0

        # Increase for technical terms
        technical_terms = [
            "algorithm",
            "architecture",
            "theory",
            "advanced",
            "complex",
            "physics",
            "mathematics",
        ]
        tech_score = sum(1 for term in technical_terms if term in text.lower()) * 0.1

        return min(1.0, 0.3 + duration_factor * 0.5 + tech_score)

    def _estimate_quality(self, view_count: int, like_count: int) -> float:
        """Estimate quality rating based on engagement metrics"""
        if view_count == 0:
            return 3.0

        like_ratio = like_count / max(1, view_count)
        # Map like ratio to 1-5 scale
        quality = 2.0 + (like_ratio * 30) * 3  # Higher ratio = higher quality
        return min(5.0, max(1.0, quality))

    def _extract_category(self, description: str, title: str) -> str:
        """Extract category from content using AI"""
        categories_list = [
            "Programming",
            "Web Development",
            "Data Science",
            "Music",
            "Gaming",
            "Education",
            "Entertainment",
            "Fitness",
            "Wellness",
            "Technology",
            "Finance",
            "Cooking",
            "Art",
            "Vlog",
        ]

        text = f"{title} {description}"[:512]

        if self.ai_enabled:
            try:
                result = self.classifier(text, categories_list)
                return result["labels"][0]
            except Exception as e:
                print(f"⚠ AI Category inference failed: {e}")

        # Fallback Keywords
        categories_keywords = {
            "Programming": [
                "python",
                "javascript",
                "java",
                "c++",
                "rust",
                "golang",
                "code",
                "programming",
                "developer",
                "software",
                "coding",
            ],
            "Web Development": [
                "html",
                "css",
                "react",
                "vue",
                "angular",
                "web",
                "frontend",
                "backend",
                "full stack",
                "node.js",
            ],
            "Data Science": [
                "data science",
                "machine learning",
                "ml",
                "ai",
                "neural network",
                "statistics",
                "analytics",
                "deep learning",
                "gpt",
                "llm",
            ],
            "Music": [
                "music",
                "song",
                "beat",
                "tutorial",
                "producer",
                "dj",
                "instrument",
                "guitar",
                "piano",
            ],
            "Gaming": [
                "game",
                "gameplay",
                "streaming",
                "twitch",
                "gaming",
                "playthrough",
                "walkthrough",
                "esports",
                "minecraft",
            ],
            "Education": [
                "lecture",
                "course",
                "tutorial",
                "learn",
                "school",
                "university",
                "math",
                "science",
                "history",
                "physics",
                "chemistry",
            ],
            "Entertainment": [
                "movie",
                "film",
                "comedy",
                "entertainment",
                "reaction",
                "vlog",
                "challenge",
                "prank",
                "skit",
            ],
            "Fitness": [
                "workout",
                "exercise",
                "fitness",
                "yoga",
                "gym",
                "bodybuilding",
                "weight loss",
                "cardio",
            ],
            "Wellness": [
                "meditation",
                "mental health",
                "wellness",
                "health",
                "sleep",
                "relax",
                "mindfulness",
                "anxiety",
            ],
            "Technology": [
                "tech",
                "review",
                "gadget",
                "smartphone",
                "laptop",
                "hardware",
                "software",
                "apple",
                "android",
            ],
            "Finance": [
                "money",
                "finance",
                "investing",
                "stock",
                "crypto",
                "bitcoin",
                "business",
                "economy",
                "wealth",
            ],
        }

        combined = text.lower()

        category_scores = {}
        for category, keywords in categories_keywords.items():
            score = self._count_matches(combined, keywords)
            if score > 0:
                category_scores[category] = score

        if category_scores:
            return max(category_scores, key=category_scores.get)

        return "General"

    def _get_transcript(self, video_id: str) -> Optional[str]:
        """Get video transcript if available"""
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
            text = " ".join([entry["text"] for entry in transcript])
            return text
        except:
            return None

    # ========================================================================
    # CONVERSION
    # ========================================================================

    def convert_to_content_metadata(self, video_data: Dict) -> ContentMetadata:
        """Convert raw video data to ContentMetadata"""
        return ContentMetadata(**video_data)

    def convert_batch_to_content_metadata(
        self, videos: List[Dict]
    ) -> List[ContentMetadata]:
        """Convert multiple videos to ContentMetadata"""
        return [self.convert_to_content_metadata(v) for v in videos if v]
