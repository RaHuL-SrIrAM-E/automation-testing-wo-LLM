# API Test Generator for Karate Framework

A **template-based system** that generates executable Karate test suites from JSON API sequences, Postman collections, and parameter mappings. This system operates **deterministically without external AI/LLM dependencies**, providing reliable and consistent test generation.

## 🚀 Features

- **Template-Based Generation**: Uses Jinja2 templates for deterministic Karate test creation
- **Multiple Input Sources**: Supports JSON API sequences and Postman collections
- **Dependency Resolution**: Automatically resolves API call dependencies and execution order
- **Comprehensive Validation**: Built-in validation for inputs, templates, and generated code
- **Test Execution**: Integrated test runner with parallel execution support
- **Multi-Format Reports**: Generates reports in HTML, JSON, XML, Markdown, and CSV formats
- **No External Dependencies**: Works completely offline without AI/LLM services

## 🏗️ Architecture

The system is built with a modular architecture consisting of:

- **Input Parser**: Processes JSON sequences and Postman collections
- **Template Engine**: Jinja2-based template processing with custom filters
- **Test Generator**: Converts structured data to Karate feature files
- **Dependency Resolver**: Handles variable dependencies between API calls
- **Test Executor**: Runs generated Karate tests
- **Report Generator**: Creates comprehensive execution reports

## 📋 Requirements

- Python 3.9+
- Java 11+ (for Karate test execution)
- Maven (optional, for Maven-based execution)

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd api-test-generator
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Java installation**:
   ```bash
   java -version
   mvn --version  # Optional
   ```

## 🚀 Quick Start

### Basic Usage

```python
from src.main import APITestGenerator

# Initialize the generator
generator = APITestGenerator()

# Generate and execute tests
result = generator.generate_and_execute(
    sequence_file="inputs/api_sequence.json",
    postman_collections=["inputs/postman_collections/auth.json"],
    output_dir="outputs/generated_tests"
)

print(f"Generated {result['generation']['files_created']} feature files")
print(f"Success rate: {result['execution']['success_rate']}%")
```

### Command Line Usage

```bash
# Generate tests from API sequence
python -m src.main --sequence inputs/api_sequence.json

# Generate tests from Postman collection
python -m src.main --postman inputs/postman_collections/auth.json

# Generate tests from input directory
python -m src.main --input-dir inputs/

# Custom output directory
python -m src.main --input-dir inputs/ --output-dir my_tests/

# Skip test execution (generate only)
python -m src.main --input-dir inputs/ --no-execute

# Skip report generation
python -m src.main --input-dir inputs/ --no-reports
```

## 📁 Project Structure

```
api_test_generator/
├── src/                          # Source code
│   ├── __init__.py
│   ├── main.py                   # Main orchestration
│   ├── exceptions.py             # Custom exceptions
│   ├── input_parser.py           # Input processing
│   ├── template_engine.py        # Jinja2 template engine
│   ├── test_generator.py         # Karate test generation
│   ├── dependency_resolver.py    # Dependency handling
│   ├── test_executor.py          # Test execution
│   ├── report_generator.py       # Report generation
│   ├── validators.py             # Input validation
│   ├── data_generators.py        # Test data generation
│   └── karate_helpers.py         # Karate utilities
├── templates/                    # Jinja2 templates
│   ├── feature_template.j2       # Main feature template
│   ├── scenario_template.j2      # Scenario template
│   ├── background_template.j2    # Background template
│   └── validation_template.j2    # Validation template
├── inputs/                       # Sample input files
│   ├── api_sequence.json         # API sequence example
│   └── postman_collections/      # Postman collections
├── outputs/                      # Generated outputs
│   ├── generated_tests/          # Generated Karate files
│   └── reports/                  # Execution reports
├── config/                       # Configuration
│   └── config.yaml               # Main configuration
├── requirements.txt               # Python dependencies
└── README.md                     # This file
```

## 📝 Input Format

### API Sequence JSON

```json
{
  "name": "Test Suite Name",
  "description": "Test suite description",
  "base_config": {
    "base_url": "https://api.example.com",
    "timeout": 30000,
    "auth": {
      "type": "bearer",
      "token": "{{auth_token}}"
    }
  },
  "scenarios": [
    {
      "name": "Scenario Name",
      "description": "Scenario description",
      "sequence": [
        {
          "step": 1,
          "name": "Step Name",
          "api_call": {
            "method": "POST",
            "endpoint": "/api/endpoint",
            "headers": {"Content-Type": "application/json"},
            "body": {"key": "value"}
          },
          "validations": {
            "status_code": 200,
            "response_body": {
              "required_fields": ["field1", "field2"],
              "field_validations": {
                "field1": "expected_value",
                "field2": "match_pattern:^[0-9]+$"
              }
            }
          },
          "data_extraction": {
            "var_name": "response.field.path"
          }
        }
      ]
    }
  ]
}
```

### Postman Collection

The system automatically converts Postman collections to the internal format, extracting:
- Request methods and endpoints
- Headers and authentication
- Request bodies
- Variables and environment settings

## 🎯 Template System

### Custom Filters

The template engine includes custom Jinja2 filters:

- `tojson`: Convert Python objects to JSON strings
- `karate_assertion`: Generate Karate assertion statements
- `sanitize_variable`: Clean variable names for Karate compatibility
- `format_json_path`: Format JSON paths for Karate syntax

### Custom Functions

Built-in functions for test data generation:

- `generate_uuid()`: Generate UUID strings
- `generate_timestamp()`: Generate timestamps
- `generate_random_email()`: Generate random email addresses

### Template Variables

Templates support dynamic variables:

- `{{uuid}}`: Generate UUID
- `{{timestamp}}`: Generate timestamp
- `{{email}}`: Generate email
- `{{random_string}}`: Generate random string
- `{{random_number}}`: Generate random number

## ⚙️ Configuration

### config.yaml

```yaml
karate:
  java_home: "/usr/lib/jvm/java-11-openjdk"
  maven_cmd: "mvn test"
  test_timeout: 300
  parallel_execution: true
  max_threads: 3

templates:
  feature_template: "feature_template.j2"
  scenario_template: "scenario_template.j2"
  custom_templates_dir: "templates/custom"

execution:
  output_dir: "outputs/generated_tests"
  reports_dir: "outputs/reports"
  cleanup_after_test: true
  preserve_generated_files: false

validation:
  strict_mode: true
  validate_json_schema: true
  check_endpoint_accessibility: false
```

## 🔧 Advanced Usage

### Custom Templates

Create custom Jinja2 templates for specialized test scenarios:

```bash
# Use custom template directory
python -m src.main --input-dir inputs/ --template-dir custom_templates/
```

### Dependency Resolution

The system automatically resolves dependencies between API calls:

```python
from src.dependency_resolver import DependencyResolver

resolver = DependencyResolver()
dependency_graph = resolver.build_dependency_graph(api_sequence)
execution_order = resolver.resolve_execution_order(dependency_graph)
```

### Custom Data Generation

Extend the data generator with custom patterns:

```python
from src.data_generators import TestDataGenerator

# Generate custom test data
custom_data = TestDataGenerator.generate_test_data("custom_type", pattern="custom_pattern")
```

## 📊 Output and Reports

### Generated Karate Files

The system generates standard Karate feature files:

```karate
Feature: Generated Test Suite
  Generated from API sequence

  Background:
    * url 'https://api.example.com'
    * configure connectTimeout = 30000
    * configure readTimeout = 30000

  Scenario: Step Name
    # Step 1: Step Name
    Given path '/api/endpoint'
    And header Content-Type = 'application/json'
    And request {"key": "value"}
    When method POST
    Then status 200
    And match response.field1 == '#present'
    And match response.field2 == 'expected_value'
```

### Report Formats

- **HTML**: Interactive web report with charts and tables
- **JSON**: Machine-readable structured data
- **XML**: Standard XML format for integration
- **Markdown**: Documentation-friendly format
- **CSV**: Spreadsheet-compatible format

## 🧪 Testing

### Run Unit Tests

```bash
pytest tests/
```

### Test Template Generation

```bash
# Test with sample data
python -m src.main --input-dir inputs/ --no-execute
```

### Validate Generated Tests

```bash
# Check Karate syntax
python -c "
from src.test_generator import KarateTestGenerator
generator = KarateTestGenerator()
validation = generator.validate_generated_tests()
print(f'Valid files: {len(validation[\"valid_files\"])}')
print(f'Invalid files: {len(validation[\"invalid_files\"])}')
"
```

## 🚨 Troubleshooting

### Common Issues

1. **Java not found**: Ensure Java 11+ is installed and in PATH
2. **Template errors**: Check Jinja2 template syntax and variable references
3. **Dependency conflicts**: Verify all Python dependencies are compatible
4. **Permission errors**: Ensure write access to output directories

### Debug Mode

Enable verbose logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

generator = APITestGenerator()
# ... rest of code
```

### Validation Errors

The system provides detailed validation error messages:

```python
from src.validators import InputValidator

try:
    InputValidator.validate_api_sequence(data)
except ValidationError as e:
    print(f"Validation failed: {e}")
```

## 🤝 Contributing

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Install development dependencies
4. Make changes and add tests
5. Submit a pull request

### Code Style

- Follow PEP 8 guidelines
- Add type hints for all functions
- Include docstrings for all classes and methods
- Write unit tests for new functionality

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Karate Framework**: For the excellent testing framework
- **Jinja2**: For the powerful template engine
- **Rich**: For beautiful console output
- **NetworkX**: For dependency graph operations

## 📞 Support

For questions, issues, or contributions:

- Create an issue on GitHub
- Check the documentation
- Review the sample files in the `inputs/` directory

---

**Built with ❤️ for reliable, deterministic API testing**
