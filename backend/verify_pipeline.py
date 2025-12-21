
from pathlib import Path
import traceback
import sys

print("Python executable:", sys.executable)
print("Path:", sys.path)

try:
    print("Importing ContentSyncPipeline...")
    from lumen.content_sync import ContentSyncPipeline
    
    print("Initializing pipeline...")
    chroma_dir = Path("./chroma_db")
    pipeline = ContentSyncPipeline(chroma_persist_dir=chroma_dir)
    print("✅ Pipeline initialized successfully")

except Exception as e:
    print(f"❌ Failed: {e}")
    traceback.print_exc()
