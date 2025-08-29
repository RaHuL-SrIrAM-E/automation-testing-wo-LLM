#!/usr/bin/env python3
"""
Basic test to verify the API Test Generator components work correctly
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.validators import InputValidator
from src.data_generators import TestDataGenerator
from src.karate_helpers import KarateHelpers


def test_validators():
    """Test input validators"""
    print("🧪 Testing Input Validators...")
    
    # Test URL validation
    assert InputValidator.validate_url("https://api.example.com") == True
    assert InputValidator.validate_url("http://localhost:8080") == True
    assert InputValidator.validate_url("invalid-url") == False
    
    # Test HTTP method validation
    assert InputValidator.validate_http_method("GET") == True
    assert InputValidator.validate_http_method("POST") == True
    assert InputValidator.validate_http_method("INVALID") == False
    
    # Test status code validation
    assert InputValidator.validate_status_code(200) == True
    assert InputValidator.validate_status_code(404) == True
    assert InputValidator.validate_status_code(999) == False
    
    print("✅ Input validators working correctly")


def test_data_generators():
    """Test data generators"""
    print("🧪 Testing Data Generators...")
    
    # Test UUID generation
    uuid1 = TestDataGenerator.generate_uuid()
    uuid2 = TestDataGenerator.generate_uuid()
    assert uuid1 != uuid2
    assert len(uuid1) == 36
    
    # Test timestamp generation
    timestamp = TestDataGenerator.generate_timestamp()
    assert len(timestamp) > 0
    
    # Test email generation
    email = TestDataGenerator.generate_random_email()
    assert "@" in email
    assert email.endswith("test.com")
    
    # Test random string generation
    random_str = TestDataGenerator.generate_random_string(10)
    assert len(random_str) == 10
    
    print("✅ Data generators working correctly")


def test_karate_helpers():
    """Test Karate helpers"""
    print("🧪 Testing Karate Helpers...")
    
    # Test variable name sanitization
    sanitized = KarateHelpers.sanitize_variable_name("test-var@123")
    assert sanitized == "test_var_123"
    
    # Test JSON path formatting
    formatted = KarateHelpers.format_json_path("response.data.items[0].name")
    assert formatted == "data.items[0].name"
    
    # Test assertion generation
    assertion = KarateHelpers.generate_karate_assertion("field", "value")
    assert "match response.field" in assertion
    
    print("✅ Karate helpers working correctly")


def main():
    """Run all tests"""
    print("🚀 Running Basic Component Tests")
    print("=" * 40)
    
    try:
        test_validators()
        test_data_generators()
        test_karate_helpers()
        
        print("\n🎉 All tests passed successfully!")
        print("The API Test Generator components are working correctly.")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
