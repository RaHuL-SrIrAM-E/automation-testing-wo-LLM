#!/usr/bin/env python3
"""
Example script demonstrating the API Test Generator
"""

import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from main import APITestGenerator


def main():
    """Run example test generation"""
    
    print("🚀 API Test Generator - Example Usage")
    print("=" * 50)
    
    # Check if input files exist
    inputs_dir = Path("inputs")
    if not inputs_dir.exists():
        print("❌ Inputs directory not found. Please create 'inputs/' directory with sample files.")
        return
    
    # Initialize generator
    try:
        generator = APITestGenerator()
        print("✅ Generator initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize generator: {e}")
        return
    
    # Generate tests from input directory
    try:
        print("\n📝 Generating tests from input directory...")
        result = generator.generate_and_execute(
            input_directory="inputs/",
            output_dir="outputs/generated_tests",
            execute_tests=False,  # Skip execution for demo
            generate_reports=True
        )
        
        print("✅ Test generation completed successfully!")
        
        # Display summary
        print("\n📊 Generation Summary:")
        print(f"  • Files created: {result['generation']['files_created']}")
        print(f"  • Scenarios generated: {len(result['generation']['total_scenarios'])}")
        print(f"  • Total steps: {result['generation']['generation_stats']['total_steps']}")
        
        if result['reports']:
            print(f"  • Reports generated: {len(result['reports'])} formats")
            for format_type, path in result['reports'].items():
                print(f"    - {format_type.upper()}: {path}")
        
        # Show generated files
        generated_files = generator.test_generator.get_generated_files()
        if generated_files:
            print(f"\n📁 Generated files:")
            for file_path in generated_files:
                print(f"  • {file_path}")
        
        # Validate generated tests
        print("\n🔍 Validating generated tests...")
        validation = generator.test_generator.validate_generated_tests()
        print(f"  • Valid files: {len(validation['valid_files'])}")
        print(f"  • Invalid files: {len(validation['invalid_files'])}")
        
        if validation['errors']:
            print(f"  • Errors: {len(validation['errors'])}")
            for error in validation['errors']:
                print(f"    - {error}")
        
        print("\n🎉 Example completed successfully!")
        print("\nTo run the generated tests:")
        print("1. Ensure Java 11+ is installed")
        print("2. Run: python -m src.main --input-dir inputs/")
        
    except Exception as e:
        print(f"❌ Test generation failed: {e}")
        return
    
    finally:
        # Cleanup
        try:
            generator.cleanup()
            print("🧹 Cleanup completed")
        except Exception as e:
            print(f"⚠️  Cleanup warning: {e}")


if __name__ == "__main__":
    main()
