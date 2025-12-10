"""
Script to initialize and populate vector database with medicine data.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.vectordb.indexer import get_medicine_indexer
from src.utils.logger import get_logger
from config import settings

logger = get_logger(__name__)


def main():
    """Main function to setup vector database."""
    print("=" * 60)
    print("Medicine Vector Database Setup")
    print("=" * 60)
    print()
    
    try:
        # Initialize indexer
        print("📦 Initializing medicine indexer...")
        indexer = get_medicine_indexer()
        
        # Check if medicines.json exists
        if not settings.medicines_json_path.exists():
            print(f"❌ Error: medicines.json not found at {settings.medicines_json_path}")
            print("Please ensure the file exists and try again.")
            return False
        
        print(f"✅ Found medicines.json at {settings.medicines_json_path}")
        print()
        
        # Load medicines
        print("📖 Loading medicines from JSON...")
        medicines = indexer.load_medicines_from_json()
        print(f"✅ Loaded {len(medicines)} medicines")
        print()
        
        # Index medicines
        print("🔄 Indexing medicines in vector database...")
        print("This may take a few minutes depending on the number of medicines...")
        print()
        
        success = indexer.index_all_medicines()
        
        if success:
            print()
            print("=" * 60)
            print("✅ Vector Database Setup Complete!")
            print("=" * 60)
            print()
            
            # Show stats
            stats = indexer.get_index_stats()
            print("📊 Index Statistics:")
            print(f"  • Indexed medicines: {stats['indexed_count']}")
            print(f"  • Total in JSON: {stats['json_count']}")
            print(f"  • Collection name: {stats['collection_name']}")
            print(f"  • Storage path: {stats['storage_path']}")
            print()
            
            if stats['in_sync']:
                print("✅ Index is in sync with JSON file")
            else:
                print("⚠️ Warning: Index may not be in sync with JSON file")
            
            return True
        else:
            print()
            print("❌ Failed to index medicines")
            return False
        
    except Exception as e:
        logger.error(f"Error setting up vector database: {e}")
        print(f"\n❌ Error: {str(e)}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)