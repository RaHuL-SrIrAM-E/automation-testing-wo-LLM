"""
Template engine for generating Karate tests using Jinja2
"""

import os
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from jinja2 import Environment, FileSystemLoader, Template, TemplateError
from src.exceptions import TemplateGenerationError
from src.karate_helpers import KarateHelpers
from src.data_generators import TestDataGenerator


class TemplateEngine:
    """Jinja2 template engine for Karate test generation"""
    
    def __init__(self, template_dir: str = "templates"):
        self.template_dir = Path(template_dir)
        self.karate_helpers = KarateHelpers()
        self.data_generator = TestDataGenerator()
        self.jinja_env = self._setup_jinja_environment()
    
    def _setup_jinja_environment(self) -> Environment:
        """Setup Jinja2 environment with custom filters and functions"""
        if not self.template_dir.exists():
            raise TemplateGenerationError(f"Template directory not found: {self.template_dir}")
        
        env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            trim_blocks=True,
            lstrip_blocks=True,
            keep_trailing_newline=True
        )
        
        # Add custom filters
        env.filters['tojson'] = self._tojson_filter
        env.filters['karate_assertion'] = self._karate_assertion_filter
        env.filters['sanitize_variable'] = self._sanitize_variable_filter
        env.filters['format_json_path'] = self._format_json_path_filter
        
        # Add custom functions
        env.globals['generate_uuid'] = self.data_generator.generate_uuid
        env.globals['generate_timestamp'] = self.data_generator.generate_timestamp
        env.globals['generate_random_email'] = self.data_generator.generate_random_email
        env.globals['karate_helpers'] = self.karate_helpers
        
        return env
    
    def _tojson_filter(self, value: Any) -> str:
        """Custom filter to convert Python objects to JSON strings"""
        import json
        try:
            return json.dumps(value, ensure_ascii=False)
        except (TypeError, ValueError):
            return str(value)
    
    def _karate_assertion_filter(self, field: str, expected_value: Any, operator: str = "==") -> str:
        """Custom filter to generate Karate assertions"""
        return self.karate_helpers.generate_karate_assertion(field, expected_value, operator)
    
    def _sanitize_variable_filter(self, name: str) -> str:
        """Custom filter to sanitize variable names"""
        return self.karate_helpers.sanitize_variable_name(name)
    
    def _format_json_path_filter(self, path: str) -> str:
        """Custom filter to format JSON paths"""
        return self.karate_helpers.format_json_path(path)
    
    def render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render a template with given context
        
        Args:
            template_name: Name of the template file
            context: Context data for template rendering
            
        Returns:
            Rendered template content
            
        Raises:
            TemplateGenerationError: If template rendering fails
        """
        try:
            template = self.jinja_env.get_template(template_name)
            return template.render(**context)
        except TemplateError as e:
            raise TemplateGenerationError(f"Template rendering failed for {template_name}: {e}")
        except Exception as e:
            raise TemplateGenerationError(f"Unexpected error rendering template {template_name}: {e}")
    
    def generate_feature_file(self, test_suite_data: Dict[str, Any]) -> str:
        """Generate complete Karate feature file from test suite data
        
        Args:
            test_suite_data: Test suite configuration and scenarios
            
        Returns:
            Generated Karate feature file content
        """
        try:
            # Prepare context for feature template
            context = self._prepare_feature_context(test_suite_data)
            
            # Render the feature template
            return self.render_template("feature_template.j2", context)
            
        except Exception as e:
            raise TemplateGenerationError(f"Failed to generate feature file: {e}")
    
    def _prepare_feature_context(self, test_suite_data: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare context data for feature template rendering
        
        Args:
            test_suite_data: Test suite data
            
        Returns:
            Context dictionary for template rendering
        """
        context = {
            "test_suite": {
                "name": test_suite_data.get("name", "API Test Suite"),
                "description": test_suite_data.get("description", "Generated API test suite")
            },
            "base_config": test_suite_data.get("base_config", {}),
            "global_variables": test_suite_data.get("global_variables", {}),
            "scenarios": []
        }
        
        # Generate authentication setup
        auth_config = context["base_config"].get("auth", {})
        if auth_config:
            context["auth_setup"] = self.karate_helpers.generate_auth_setup(auth_config)
        else:
            context["auth_setup"] = []
        
        # Generate custom functions
        context["custom_functions"] = self._generate_custom_functions(test_suite_data)
        
        # Process scenarios
        scenarios_data = test_suite_data.get("scenarios", [])
        for scenario_data in scenarios_data:
            rendered_scenario = self._render_scenario(scenario_data)
            context["scenarios"].append(rendered_scenario)
        
        return context
    
    def _render_scenario(self, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """Render individual scenario template
        
        Args:
            scenario_data: Scenario configuration data
            
        Returns:
            Rendered scenario content
        """
        try:
            # Prepare scenario context
            scenario_context = {
                "scenario": scenario_data,
                "karate_helpers": self.karate_helpers
            }
            
            # Render scenario template
            rendered_content = self.render_template("scenario_template.j2", scenario_context)
            
            return {
                "name": scenario_data.get("name", "Unnamed Scenario"),
                "description": scenario_data.get("description", ""),
                "rendered_content": rendered_content
            }
            
        except Exception as e:
            raise TemplateGenerationError(f"Failed to render scenario: {e}")
    
    def _generate_custom_functions(self, test_suite_data: Dict[str, Any]) -> List[str]:
        """Generate custom Karate functions based on test suite data
        
        Args:
            test_suite_data: Test suite data
            
        Returns:
            List of custom function definitions
        """
        functions = []
        
        # Generate utility functions
        utility_functions = [
            self.karate_helpers.generate_karate_function(
                "generateTestData",
                ["dataType", "pattern"],
                [
                    "* if (dataType == 'uuid') {",
                    "    * def result = java.util.UUID.randomUUID().toString()",
                    "} else if (dataType == 'timestamp') {",
                    "    * def result = java.time.Instant.now().toString()",
                    "} else if (dataType == 'email') {",
                    "    * def result = 'test_' + java.util.UUID.randomUUID().toString().substring(0, 8) + '@test.com'",
                    "} else {",
                    "    * def result = 'default_value'",
                    "}",
                    "* return result"
                ]
            ),
            self.karate_helpers.generate_karate_function(
                "waitForCondition",
                ["condition", "timeout"],
                [
                    "* def startTime = java.lang.System.currentTimeMillis()",
                    "* def maxWait = timeout",
                    "* def result = false",
                    "* while (!result && (java.lang.System.currentTimeMillis() - startTime) < maxWait) {",
                    "    * try {",
                    "        * eval result = " + "{{" + "condition" + "}}",
                    "    } catch (e) {",
                    "        * def sleep = function(millis){ java.lang.Thread.sleep(millis) }",
                    "        * call sleep 1000",
                    "    }",
                    "}",
                    "* return result"
                ]
            )
        ]
        
        functions.extend(utility_functions)
        
        # Add custom functions from test suite data
        custom_funcs = test_suite_data.get("custom_functions", [])
        for func in custom_funcs:
            functions.append(self.karate_helpers.generate_karate_function(
                func.get("name", "customFunction"),
                func.get("parameters", []),
                func.get("body", [])
            ))
        
        return functions
    
    def generate_background_section(self, base_config: Dict[str, Any], 
                                  global_variables: Dict[str, Any] = None) -> str:
        """Generate Background section with setup
        
        Args:
            base_config: Base configuration data
            global_variables: Global variables dictionary
            
        Returns:
            Generated Background section content
        """
        try:
            context = {
                "base_config": base_config,
                "global_variables": global_variables or {},
                "auth_setup": [],
                "custom_functions": [],
                "test_data": [],
                "common_headers": {}
            }
            
            # Generate authentication setup
            auth_config = base_config.get("auth", {})
            if auth_config:
                context["auth_setup"] = self.karate_helpers.generate_auth_setup(auth_config)
            
            # Generate test data
            context["test_data"] = self._generate_test_data_setup(base_config)
            
            # Generate common headers
            context["common_headers"] = base_config.get("common_headers", {})
            
            return self.render_template("background_template.j2", context)
            
        except Exception as e:
            raise TemplateGenerationError(f"Failed to generate background section: {e}")
    
    def _generate_test_data_setup(self, base_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate test data setup for background
        
        Args:
            base_config: Base configuration data
            
        Returns:
            List of test data items
        """
        test_data = []
        
        # Generate common test data
        common_data = [
            {"name": "testUserId", "value": self.data_generator.generate_uuid()},
            {"name": "testEmail", "value": self.data_generator.generate_random_email()},
            {"name": "testTimestamp", "value": self.data_generator.generate_timestamp()}
        ]
        
        test_data.extend(common_data)
        
        # Add custom test data from config
        custom_data = base_config.get("test_data", [])
        for item in custom_data:
            if isinstance(item, dict) and "name" in item and "value" in item:
                test_data.append(item)
            elif isinstance(item, str):
                # Generate data based on type
                if item == "uuid":
                    test_data.append({"name": f"generated_{item}", "value": self.data_generator.generate_uuid()})
                elif item == "email":
                    test_data.append({"name": f"generated_{item}", "value": self.data_generator.generate_random_email()})
                elif item == "timestamp":
                    test_data.append({"name": f"generated_{item}", "value": self.data_generator.generate_timestamp()})
        
        return test_data
    
    def generate_validation_section(self, validations: Dict[str, Any]) -> str:
        """Generate validation section for a step
        
        Args:
            validations: Validation configuration data
            
        Returns:
            Generated validation content
        """
        try:
            context = {
                "status_code": validations.get("status_code", 200),
                "response_time_ms": validations.get("response_time_ms"),
                "response_body": validations.get("response_body", {}),
                "array_validations": validations.get("array_validations", {}),
                "schema_validation": validations.get("schema_validation"),
                "custom_validations": validations.get("custom_validations", [])
            }
            
            return self.render_template("validation_template.j2", context)
            
        except Exception as e:
            raise TemplateGenerationError(f"Failed to generate validation section: {e}")
    
    def generate_data_table(self, table_data: List[Dict[str, Any]]) -> str:
        """Generate Karate data table
        
        Args:
            table_data: List of dictionaries representing table rows
            
        Returns:
            Generated data table content
        """
        return self.karate_helpers.generate_karate_table(table_data)
    
    def generate_loop_structure(self, array_var: str, loop_body: List[str]) -> str:
        """Generate Karate loop structure
        
        Args:
            array_var: Variable containing array to iterate over
            loop_body: List of statements to execute in loop
            
        Returns:
            Generated loop structure content
        """
        return self.karate_helpers.generate_karate_loop(array_var, loop_body)
    
    def generate_conditional_structure(self, condition: str, true_body: List[str], 
                                     false_body: Optional[List[str]] = None) -> str:
        """Generate Karate conditional structure
        
        Args:
            condition: Condition expression
            true_body: Statements to execute when condition is true
            false_body: Optional statements to execute when condition is false
            
        Returns:
            Generated conditional structure content
        """
        return self.karate_helpers.generate_karate_conditional(condition, true_body, false_body)
    
    def add_custom_filter(self, name: str, filter_func):
        """Add custom Jinja2 filter
        
        Args:
            name: Filter name
            filter_func: Filter function
        """
        self.jinja_env.filters[name] = filter_func
    
    def add_custom_function(self, name: str, func):
        """Add custom Jinja2 function
        
        Args:
            name: Function name
            func: Function object
        """
        self.jinja_env.globals[name] = func
    
    def get_available_templates(self) -> List[str]:
        """Get list of available template files
        
        Returns:
            List of template filenames
        """
        if not self.template_dir.exists():
            return []
        
        return [f.name for f in self.template_dir.glob("*.j2")]
    
    def validate_template(self, template_name: str, context: Dict[str, Any]) -> bool:
        """Validate that a template can be rendered with given context
        
        Args:
            template_name: Name of template to validate
            context: Context data for validation
            
        Returns:
            True if template is valid, False otherwise
        """
        try:
            self.render_template(template_name, context)
            return True
        except TemplateGenerationError:
            return False
