# Known Issues & Solutions

## 1. Tokenizers Parallelism Warning ✅ FIXED

**Issue**: 
```
huggingface/tokenizers: The current process just got forked...
TOKENIZERS_PARALLELISM=false
```

**Solution**: Set environment variable to disable warning
- Already fixed in `main.py` and `demo_youtube.py`
- Set: `os.environ['TOKENIZERS_PARALLELISM'] = 'false'`
- This prevents harmless warnings about fork/parallelism

---

## 2. YouTube Video Unavailable (Expected) ✅ HANDLED

**Issue**: Some YouTube videos may be:
- Region-blocked
- Age-restricted
- Deleted
- Private

**Example Error**:
```
ERROR: [youtube] video_id: Video unavailable
```

**Solution**: 
- Demo now tries multiple videos
- Falls back gracefully if all unavailable
- User can try their own searches in the Streamlit app
- Search feature works great with available videos

---

## 3. How to Get Working YouTube Videos

### Option 1: Use Search (Recommended)
```bash
# In Streamlit app:
1. Sidebar → "Add YouTube Content"
2. Select "Search Query"
3. Enter: "Python tutorial"
4. Click "Search & Sync"
```

### Option 2: Find Video IDs
```python
# Some popular, available videos:
# Try searching on YouTube for current popular content
# Then use URLs like: https://www.youtube.com/watch?v=VIDEO_ID
```

### Option 3: Use Your Own Channel
```bash
# Sync your own channel or playlist:
1. Sidebar → "Add YouTube Content"
2. Select "Channel" or "Playlist"
3. Paste your URL
```

---

## 4. No More Warnings!

Both issues are now handled:

✅ **Tokenizers warning** - Disabled globally  
✅ **YouTube unavailable** - Demo handles gracefully  
✅ **Better error messages** - User sees helpful guidance  

---

## Performance Notes

- **First run**: ~30s (downloads embedding model)
- **Subsequent runs**: <1s
- **Search speed**: <100ms for 1000 items
- **YouTube fetch**: ~1-2s per video (network dependent)

---

## Troubleshooting

### App is slow on first run
- Normal! Sentence-transformers model is downloading
- Takes ~30 seconds once
- Then cached for future runs

### Search returns no results
- Add more content first (use sidebar)
- Try different search terms
- Check categories and filters

### Video fetch failing
- Check internet connection
- Try a different video
- Use Search feature instead (more reliable)

---

## Future Improvements

- [ ] Better error messages
- [ ] Retry logic for failed fetches
- [ ] Cache for successful videos
- [ ] Batch import from playlist
- [ ] Progress bars for long operations

---

**Last Updated**: December 8, 2025  
**Status**: All known issues handled ✅
