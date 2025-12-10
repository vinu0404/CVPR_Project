"""
Script to test AWS Textract connection and functionality.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ocr.textract_service import get_textract_service
from src.utils.logger import get_logger
from config import settings

logger = get_logger(__name__)


def test_connection():
    """Test AWS Textract connection."""
    print("=" * 60)
    print("AWS Textract Connection Test")
    print("=" * 60)
    print()
    
    try:
        # Initialize service
        print("🔌 Initializing Textract service...")
        textract = get_textract_service()
        print("✅ Textract service initialized")
        print()
        
        # Test with sample text
        print("📝 Testing text extraction with sample image...")
        
        # Check if sample images exist
        sample_dir = settings.data_dir / "sample_images"
        if not sample_dir.exists() or not any(sample_dir.iterdir()):
            print("⚠️ No sample images found in data/sample_images/")
            print("Please add a sample medicine image to test extraction")
            return False
        
        # Get first image
        sample_images = list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png"))
        if not sample_images:
            print("⚠️ No .jpg or .png images found in sample_images/")
            return False
        
        test_image = sample_images[0]
        print(f"Using test image: {test_image.name}")
        print()
        
        # Extract text
        result = textract.extract_text_from_file(str(test_image))
        
        if result['success']:
            print("✅ Text extraction successful!")
            print()
            print("📊 Extraction Results:")
            print(f"  • Lines detected: {len(result['lines'])}")
            print(f"  • Words detected: {len(result['words'])}")
            print(f"  • Average confidence: {result['confidence']}%")
            print()
            print("📄 Extracted Text (first 500 characters):")
            print("-" * 60)
            print(result['full_text'][:500])
            if len(result['full_text']) > 500:
                print("...")
            print("-" * 60)
            print()
            print("✅ Textract is working correctly!")
            return True
        else:
            print(f"❌ Text extraction failed: {result.get('error')}")
            return False
        
    except Exception as e:
        logger.error(f"Error testing Textract: {e}")
        print(f"\n❌ Error: {str(e)}")
        print()
        print("Please check:")
        print("  • AWS credentials are correct in .env file")
        print("  • AWS region is correct")
        print("  • AWS account has Textract permissions")
        return False


def main():
    """Main function."""
    success = test_connection()
    print()
    print("=" * 60)
    if success:
        print("✅ All tests passed!")
    else:
        print("❌ Tests failed. Please check the errors above.")
    print("=" * 60)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()