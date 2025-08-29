"""
Test generator that converts JSON data to Karate tests using the template engine
"""

import os
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from src.exceptions import TemplateGenerationError
from src.template_engine import TemplateEngine
from src.dependency_resolver import DependencyResolver
from src.karate_helpers import KarateHelpers


class KarateTestGenerator:
    """Generates Karate test files from JSON API sequences and Postman collections"""
    
    def __init__(self, template_dir: str = "templates", output_dir: str = "outputs/generated_tests"):
        self.template_engine = TemplateEngine(template_dir)
        self.dependency_resolver = DependencyResolver()
        self.karate_helpers = KarateHelpers()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Track generated files
        self.generated_files = []
        self.generation_stats = {
            "total_files": 0,
            "total_scenarios": 0,
            "total_steps": 0,
            "errors": []
        }
    
    def generate_feature_file(self, scenario_data: Dict[str, Any], 
                            base_config: Optional[Dict[str, Any]] = None) -> str:
        """Generate complete Karate feature file from JSON
        
        Args:
            scenario_data: Scenario configuration data
            base_config: Optional base configuration to override
            
        Returns:
            Generated Karate feature file content
        """
        try:
            # Prepare test suite data
            test_suite_data = self._prepare_test_suite_data(scenario_data, base_config)
            
            # Generate feature file content
            feature_content = self.template_engine.generate_feature_file(test_suite_data)
            
            return feature_content
            
        except Exception as e:
            error_msg = f"Failed to generate feature file for scenario '{scenario_data.get('name', 'Unknown')}': {e}"
            self.generation_stats["errors"].append(error_msg)
            raise TemplateGenerationError(error_msg)
    
    def _prepare_test_suite_data(self, scenario_data: Dict[str, Any], 
                                base_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Prepare test suite data for template rendering
        
        Args:
            scenario_data: Scenario configuration data
            base_config: Optional base configuration to override
            
        Returns:
            Prepared test suite data
        """
        # Use provided base config or extract from scenario
        if base_config is None:
            base_config = scenario_data.get("base_config", {})
        
        # Prepare test suite structure
        test_suite = {
            "name": scenario_data.get("name", "Generated Test Suite"),
            "description": scenario_data.get("description", "Generated from API sequence"),
            "base_config": base_config,
            "global_variables": {},
            "scenarios": [scenario_data]
        }
        
        return test_suite
    
    def generate_background_section(self, base_config: Dict[str, Any], 
                                  global_variables: Dict[str, Any] = None) -> str:
        """Generate Background section with setup
        
        Args:
            base_config: Base configuration data
            global_variables: Global variables dictionary
            
        Returns:
            Generated Background section content
        """
        return self.template_engine.generate_background_section(base_config, global_variables)
    
    def generate_scenarios(self, api_sequence: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate individual test scenarios
        
        Args:
            api_sequence: List of API sequence steps
            
        Returns:
            List of generated scenario data
        """
        scenarios = []
        
        # Resolve dependencies and execution order
        try:
            dependency_graph = self.dependency_resolver.build_dependency_graph(api_sequence)
            execution_order = self.dependency_resolver.resolve_execution_order(dependency_graph)
            
            # Validate dependencies
            self.dependency_resolver.validate_dependencies(dependency_graph)
            
        except Exception as e:
            # If dependency resolution fails, use original order
            execution_order = [step.get("step") for step in api_sequence]
            self.generation_stats["errors"].append(f"Dependency resolution failed: {e}")
        
        # Generate scenarios based on execution order
        for step_id in execution_order:
            step_data = next((step for step in api_sequence if step.get("step") == step_id), None)
            if step_data:
                scenario = self._generate_single_scenario(step_data)
                scenarios.append(scenario)
        
        return scenarios
    
    def _generate_single_scenario(self, step_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a single scenario from step data
        
        Args:
            step_data: Single step data
            
        Returns:
            Generated scenario data
        """
        scenario = {
            "name": step_data.get("name", f"Step {step_data.get('step', 'Unknown')}"),
            "description": step_data.get("description", ""),
            "sequence": [step_data],
            "setup": [],
            "teardown": []
        }
        
        # Add setup steps if defined
        setup_steps = step_data.get("setup", [])
        if setup_steps:
            scenario["setup"] = self._generate_setup_steps(setup_steps)
        
        # Add teardown steps if defined
        teardown_steps = step_data.get("teardown", [])
        if teardown_steps:
            scenario["teardown"] = self._generate_teardown_steps(teardown_steps)
        
        return scenario
    
    def _generate_setup_steps(self, setup_steps: List[Dict[str, Any]]) -> List[str]:
        """Generate setup step statements
        
        Args:
            setup_steps: List of setup step configurations
            
        Returns:
            List of setup step statements
        """
        statements = []
        
        for step in setup_steps:
            step_type = step.get("type", "variable")
            
            if step_type == "variable":
                var_name = step.get("name")
                var_value = step.get("value")
                if var_name and var_value is not None:
                    statements.append(f"* def {var_name} = {var_value}")
            
            elif step_type == "header":
                header_name = step.get("name")
                header_value = step.get("value")
                if header_name and header_value is not None:
                    statements.append(f"* header {header_name} = '{header_value}'")
            
            elif step_type == "function":
                func_name = step.get("name")
                func_args = step.get("arguments", [])
                if func_name:
                    args_str = ", ".join(func_args) if func_args else ""
                    statements.append(f"* call {func_name} {args_str}")
        
        return statements
    
    def _generate_teardown_steps(self, teardown_steps: List[Dict[str, Any]]) -> List[str]:
        """Generate teardown step statements
        
        Args:
            teardown_steps: List of teardown step configurations
            
        Returns:
            List of teardown step statements
        """
        statements = []
        
        for step in teardown_steps:
            step_type = step.get("type", "cleanup")
            
            if step_type == "cleanup":
                resource = step.get("resource")
                if resource:
                    statements.append(f"* call cleanupResource '{resource}'")
            
            elif step_type == "function":
                func_name = step.get("name")
                func_args = step.get("arguments", [])
                if func_name:
                    args_str = ", ".join(func_args) if func_args else ""
                    statements.append(f"* call {func_name} {args_str}")
        
        return statements
    
    def generate_validations(self, validation_rules: Dict[str, Any]) -> str:
        """Generate response validation code
        
        Args:
            validation_rules: Validation configuration data
            
        Returns:
            Generated validation code
        """
        return self.template_engine.generate_validation_section(validation_rules)
    
    def handle_data_extraction(self, extractions: Dict[str, str]) -> List[str]:
        """Generate variable extraction code
        
        Args:
            extractions: Dictionary mapping variable names to JSON paths
            
        Returns:
            List of extraction statements
        """
        return self.karate_helpers.generate_data_extraction_setup(extractions)
    
    def generate_test_suite(self, test_data: Dict[str, Any], 
                           output_filename: Optional[str] = None) -> str:
        """Generate complete test suite from merged data
        
        Args:
            test_data: Merged test data from input parser
            output_filename: Optional output filename
            
        Returns:
            Path to generated feature file
        """
        try:
            # Extract scenarios from merged data
            scenarios = test_data.get("merged_scenarios", [])
            if not scenarios:
                raise TemplateGenerationError("No scenarios found in test data")
            
            # Generate feature file for each scenario
            generated_files = []
            
            for i, scenario in enumerate(scenarios):
                # Generate feature content
                feature_content = self.generate_feature_file(scenario)
                
                # Determine output filename
                if output_filename:
                    if len(scenarios) == 1:
                        filename = f"{output_filename}.feature"
                    else:
                        filename = f"{output_filename}_{i+1}.feature"
                else:
                    # Generate filename from scenario name
                    safe_name = self._sanitize_filename(scenario.get("name", f"scenario_{i+1}"))
                    filename = f"{safe_name}.feature"
                
                # Write feature file
                output_path = self.output_dir / filename
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(feature_content)
                
                generated_files.append(str(output_path))
                self.generated_files.append(str(output_path))
                
                # Update statistics
                self.generation_stats["total_files"] += 1
                self.generation_stats["total_scenarios"] += 1
                self.generation_stats["total_steps"] += len(scenario.get("sequence", []))
            
            return generated_files[0] if len(generated_files) == 1 else generated_files
            
        except Exception as e:
            error_msg = f"Failed to generate test suite: {e}"
            self.generation_stats["errors"].append(error_msg)
            raise TemplateGenerationError(error_msg)
    
    def _sanitize_filename(self, name: str) -> str:
        """Sanitize filename for filesystem compatibility
        
        Args:
            name: Original name
            
        Returns:
            Sanitized filename
        """
        import re
        
        # Remove or replace invalid characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', name)
        
        # Remove leading/trailing spaces and dots
        sanitized = sanitized.strip(' .')
        
        # Ensure it's not empty
        if not sanitized:
            sanitized = "unnamed_scenario"
        
        # Limit length
        if len(sanitized) > 100:
            sanitized = sanitized[:100]
        
        return sanitized
    
    def generate_from_directory(self, input_dir: str, output_dir: Optional[str] = None) -> List[str]:
        """Generate tests from all JSON files in a directory
        
        Args:
            input_dir: Directory containing JSON input files
            output_dir: Optional output directory override
            
        Returns:
            List of generated feature file paths
        """
        if output_dir:
            self.output_dir = Path(output_dir)
            self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Parse all JSON files in directory
        from .input_parser import InputParser
        parser = InputParser()
        test_data = parser.parse_directory(input_dir)
        
        # Generate test suite
        return self.generate_test_suite(test_data)
    
    def generate_custom_template(self, template_name: str, context: Dict[str, Any], 
                               output_filename: str) -> str:
        """Generate custom template with given context
        
        Args:
            template_name: Name of custom template
            context: Context data for template
            output_filename: Output filename
            
        Returns:
            Path to generated file
        """
        try:
            # Render custom template
            content = self.template_engine.render_template(template_name, context)
            
            # Write to file
            output_path = self.output_dir / output_filename
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.generated_files.append(str(output_path))
            self.generation_stats["total_files"] += 1
            
            return str(output_path)
            
        except Exception as e:
            error_msg = f"Failed to generate custom template {template_name}: {e}"
            self.generation_stats["errors"].append(error_msg)
            raise TemplateGenerationError(error_msg)
    
    def get_generation_stats(self) -> Dict[str, Any]:
        """Get generation statistics
        
        Returns:
            Dictionary with generation statistics
        """
        return self.generation_stats.copy()
    
    def get_generated_files(self) -> List[str]:
        """Get list of generated files
        
        Returns:
            List of generated file paths
        """
        return self.generated_files.copy()
    
    def clear_generated_files(self):
        """Clear list of generated files"""
        self.generated_files.clear()
        self.generation_stats = {
            "total_files": 0,
            "total_scenarios": 0,
            "total_steps": 0,
            "errors": []
        }
    
    def validate_generated_tests(self) -> Dict[str, Any]:
        """Validate generated Karate tests for syntax and structure
        
        Returns:
            Validation results
        """
        validation_results = {
            "valid_files": [],
            "invalid_files": [],
            "total_errors": 0,
            "errors": []
        }
        
        for file_path in self.generated_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Basic Karate syntax validation
                if self._validate_karate_syntax(content):
                    validation_results["valid_files"].append(file_path)
                else:
                    validation_results["invalid_files"].append(file_path)
                    validation_results["total_errors"] += 1
                    
            except Exception as e:
                validation_results["invalid_files"].append(file_path)
                validation_results["total_errors"] += 1
                validation_results["errors"].append(f"Error reading {file_path}: {e}")
        
        return validation_results
    
    def _validate_karate_syntax(self, content: str) -> bool:
        """Basic validation of Karate syntax
        
        Args:
            content: Karate feature file content
            
        Returns:
            True if syntax appears valid, False otherwise
        """
        # Check for required Karate elements
        required_elements = [
            "Feature:",
            "Scenario:",
            "Given",
            "When",
            "Then"
        ]
        
        content_lower = content.lower()
        
        for element in required_elements:
            if element.lower() not in content_lower:
                return False
        
        # Check for basic structure
        if content.count("Feature:") != 1:
            return False
        
        if content.count("Scenario:") < 1:
            return False
        
        return True
