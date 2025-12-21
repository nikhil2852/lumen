import os
import streamlit as st
from pathlib import Path

# Disable tokenizers parallelism warning
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

from lumen.biosensor import BioSensorEngine
from lumen.digital_twin import DigitalTwin
from lumen.reality_tuner import RealityTuner
from lumen.chameleon_ui import ChameleonUI
from lumen.narrative_engine import NarrativeEngine
from lumen.content_sync import ContentSyncPipeline


# --------------------------------------------------------
# Initialize Engines & Content Store
# --------------------------------------------------------

sensor = BioSensorEngine()
twin = DigitalTwin()
tuner = RealityTuner()
ui = ChameleonUI()
narrative = NarrativeEngine()

# Initialize content pipeline with ChromaDB
sync_pipeline = ContentSyncPipeline()

# Set page config
st.set_page_config(
    page_title="Lumen - Intelligent Content Discovery",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========================================================================
# SIDEBAR - CONTENT MANAGEMENT
# ========================================================================

with st.sidebar:
    st.header("📚 Content Management")
    
    # Tab selection
    content_tab = st.radio(
        "Choose Action",
        ["Discover Content", "Add YouTube Content", "Database Stats"]
    )
    
    if content_tab == "Add YouTube Content":
        st.subheader("Add YouTube Videos")
        
        input_type = st.selectbox(
            "Source Type",
            ["Single Video", "Search Query", "Channel", "Playlist"]
        )
        
        if input_type == "Single Video":
            video_url = st.text_input("YouTube Video URL or ID")
            if st.button("Add Video"):
                with st.spinner("Fetching video..."):
                    success = sync_pipeline.fetch_and_sync_video(video_url)
                    if success:
                        st.success("✅ Video added to database!")
                    else:
                        st.error("❌ Failed to add video")
        
        elif input_type == "Search Query":
            search_query = st.text_input("Search YouTube")
            max_results = st.slider("Max Results", 5, 50, 20)
            if st.button("Search & Sync"):
                with st.spinner(f"Searching for '{search_query}'..."):
                    count = sync_pipeline.fetch_and_sync_search(search_query, max_results)
                    st.success(f"✅ Synced {count} videos!")
        
        elif input_type == "Channel":
            channel_url = st.text_input("YouTube Channel URL")
            max_videos = st.slider("Max Videos", 10, 100, 50)
            if st.button("Fetch Channel"):
                with st.spinner("Fetching channel videos..."):
                    count = sync_pipeline.fetch_and_sync_channel(channel_url, max_videos)
                    st.success(f"✅ Synced {count} videos!")
        
        elif input_type == "Playlist":
            playlist_url = st.text_input("YouTube Playlist URL")
            max_videos = st.slider("Max Videos", 10, 200, 100)
            if st.button("Fetch Playlist"):
                with st.spinner("Fetching playlist videos..."):
                    count = sync_pipeline.fetch_and_sync_playlist(playlist_url, max_videos)
                    st.success(f"✅ Synced {count} videos!")
    
    elif content_tab == "Database Stats":
        stats = sync_pipeline.get_stats()
        
        st.metric("Total Items", stats['total_items'])
        
        if stats['categories']:
            st.subheader("📁 Categories")
            for cat, count in sorted(stats['categories'].items(), key=lambda x: x[1], reverse=True):
                st.write(f"  {cat}: {count}")

# ========================================================================
# MAIN CONTENT - DISCOVERY
# ========================================================================

st.title("✨ Lumen — Illuminate Intelligently")
st.caption("Adaptive content discovery powered by cognitive intelligence")

# Search and filter
col1, col2, col3 = st.columns(3)

with col1:
    search_query = st.text_input("Search content", placeholder="Python tutorials, meditation...")

with col2:
    categories = sync_pipeline.list_categories()
    selected_category = st.selectbox("Category", ["All"] + categories)

with col3:
    difficulty = st.selectbox("Difficulty", ["All", "beginner", "intermediate", "advanced", "expert"])

# Search button
if st.button("🔍 Search", key="main_search"):
    if search_query:
        with st.spinner("Searching..."):
            # Get recommendations
            if selected_category != "All":
                cat_filter = selected_category
            else:
                cat_filter = None
            
            if difficulty != "All":
                diff_filter = difficulty
            else:
                diff_filter = None
            
            try:
                results = sync_pipeline.chroma.search_hybrid(
                    query=search_query,
                    category=cat_filter,
                    difficulty=diff_filter,
                    limit=20
                )
            except Exception as e:
                st.error(f"Search failed: {e}")
                results = []
            
            if results:
                st.subheader(f"Found {len(results)} results")
                
                # Display results in grid
                for idx, result in enumerate(results):
                    content = result['content']
                    score = result['score']
                    
                    with st.container():
                        col1, col2 = st.columns([4, 1])
                        
                        with col1:
                            st.write(f"**{content.title}**")
                            st.caption(f"Category: {content.category} | Difficulty: {content.difficulty.value}")
                            st.write(content.description[:200] + "...")
                            
                            # Metadata
                            meta_col1, meta_col2, meta_col3 = st.columns(3)
                            with meta_col1:
                                st.metric("Match", f"{score*100:.0f}%")
                            with meta_col2:
                                st.metric("Mood", content.mood.value)
                            with meta_col3:
                                st.metric("Cognitive Load", f"{content.cognitive_load*100:.0f}%")
                            
                            # Creator and link
                            if content.creator:
                                st.write(f"📺 {content.creator}")
                            
                            st.write(f"[▶ Open Video]({content.url})")
                        
                        with col2:
                            if content.thumbnail_url:
                                st.image(content.thumbnail_url, use_container_width=True)
                        
                        st.divider()
            else:
                st.info("No results found. Try a different search or add more content.")
    else:
        st.info("Enter a search query to get started!")

# Example narrative arc
narrative.add_arc("Python Learning Path", [
    "Python Basics",
    "Data Structures",
    "Machine Learning Foundations",
    "Neural Networks"
])

# Narrative mode demo
st.subheader("📘 Narrative Mode")
if 'Python Learning Path' in narrative.arcs:
    current_step = st.selectbox("Current Step", ["None"] + narrative.arcs["Python Learning Path"])
    next_step = None if current_step == "None" else narrative.next_step("Python Learning Path", current_step)
    st.write("**Next Recommended Step:**", next_step or "Completed!")

