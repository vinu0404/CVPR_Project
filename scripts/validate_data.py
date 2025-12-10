"""
Script to validate medicines.json format and data integrity.
"""

import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def validate_medicine_entry(name: str, data: dict) -> list:
    """
    Validate a single medicine entry.
    
    Args:
        name: Medicine name
        data: Medicine data dictionary
        
    Returns:
        List of validation errors (empty if valid)
    """
    errors = []
    
    required_fields = [
        'generic_name', 'brand_names', 'category', 'description',
        'uses', 'dosage', 'side_effects', 'precautions',
        'active_ingredients', 'storage'
    ]
    
    # Check required fields
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
    
    # Validate data types
    if 'brand_names' in data and not isinstance(data['brand_names'], list):
        errors.append("'brand_names' must be a list")
    
    if 'uses' in data and not isinstance(data['uses'], list):
        errors.append("'uses' must be a list")
    
    if 'side_effects' in data and not isinstance(data['side_effects'], list):
        errors.append("'side_effects' must be a list")
    
    if 'precautions' in data and not isinstance(data['precautions'], list):
        errors.append("'precautions' must be a list")
    
    if 'dosage' in data and not isinstance(data['dosage'], dict):
        errors.append("'dosage' must be a dictionary")
    
    # Check minimum content
    if 'description' in data and len(data['description']) < 20:
        errors.append("'description' is too short (minimum 20 characters)")
    
    if 'uses' in data and len(data['uses']) < 1:
        errors.append("'uses' must have at least one entry")
    
    return errors


def main():
    """Main validation function."""
    print("=" * 60)
    print("Medicine Data Validation")
    print("=" * 60)
    print()
    
    try:
        # Check if file exists
        json_path = settings.medicines_json_path
        if not json_path.exists():
            print(f"❌ Error: medicines.json not found at {json_path}")
            return False
        
        print(f"📄 Loading: {json_path}")
        
        # Load JSON
        with open(json_path, 'r', encoding='utf-8') as f:
            medicines = json.load(f)
        
        print(f"✅ Loaded {len(medicines)} medicines")
        print()
        
        # Validate structure
        if not isinstance(medicines, dict):
            print("❌ Error: Root structure must be a dictionary")
            return False
        
        # Validate each medicine
        total_errors = 0
        medicine_errors = {}
        
        print("🔍 Validating medicine entries...")
        print()
        
        for name, data in medicines.items():
            errors = validate_medicine_entry(name, data)
            if errors:
                medicine_errors[name] = errors
                total_errors += len(errors)
        
        # Report results
        if total_errors == 0:
            print("=" * 60)
            print("✅ All Validations Passed!")
            print("=" * 60)
            print()
            print("📊 Summary:")
            print(f"  • Total medicines: {len(medicines)}")
            print(f"  • All entries valid: Yes")
            print(f"  • Errors found: 0")
            print()
            
            # Show some stats
            total_uses = sum(len(m.get('uses', [])) for m in medicines.values())
            total_side_effects = sum(len(m.get('side_effects', [])) for m in medicines.values())
            
            print("📈 Statistics:")
            print(f"  • Total uses documented: {total_uses}")
            print(f"  • Total side effects documented: {total_side_effects}")
            print(f"  • Average uses per medicine: {total_uses // len(medicines)}")
            
            return True
        else:
            print("=" * 60)
            print("❌ Validation Errors Found")
            print("=" * 60)
            print()
            print(f"Found {total_errors} errors in {len(medicine_errors)} medicines")
            print()
            
            for name, errors in medicine_errors.items():
                print(f"Medicine: {name}")
                for error in errors:
                    print(f"  ❌ {error}")
                print()
            
            return False
        
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON format: {e}")
        return False
    except Exception as e:
        logger.error(f"Error validating data: {e}")
        print(f"❌ Error: {str(e)}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)