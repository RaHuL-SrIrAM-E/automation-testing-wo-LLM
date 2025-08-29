"""
Main orchestration module for the API Test Generator
"""

import os
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel

from src.input_parser import InputParser
from src.test_generator import KarateTestGenerator
from src.test_executor import KarateTestExecutor
from src.report_generator import ReportGenerator
from src.exceptions import (
    InputParsingError, TemplateGenerationError, 
    TestExecutionError, ConfigurationError
)


class APITestGenerator:
    """Main class that orchestrates the entire test generation and execution process"""
    
    def __init__(self, config_file: str = "config/config.yaml"):
        self.console = Console()
        self.config = self._load_config(config_file)
        
        # Initialize components
        self.input_parser = InputParser()
        self.test_generator = KarateTestGenerator(
            template_dir="templates",
            output_dir=self.config.get("execution", {}).get("output_dir", "outputs/generated_tests")
        )
        self.test_executor = KarateTestExecutor(self.config)
        self.report_generator = ReportGenerator(
            output_dir=self.config.get("execution", {}).get("reports_dir", "outputs/reports")
        )
        
        # Results tracking
        self.generation_results = {}
        self.execution_results = []
        self.report_paths = {}
    
    def _load_config(self, config_file: str) -> Dict[str, Any]:
        """Load configuration from YAML file
        
        Args:
            config_file: Path to configuration file
            
        Returns:
            Configuration dictionary
            
        Raises:
            ConfigurationError: If configuration loading fails
        """
        try:
            config_path = Path(config_file)
            if not config_path.exists():
                raise ConfigurationError(f"Configuration file not found: {config_file}")
            
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            return config or {}
            
        except yaml.YAMLError as e:
            raise ConfigurationError(f"Invalid YAML in configuration file: {e}")
        except Exception as e:
            raise ConfigurationError(f"Failed to load configuration: {e}")
    
    def generate_and_execute(self, sequence_file: Optional[str] = None,
                           postman_collections: Optional[List[str]] = None,
                           input_directory: Optional[str] = None,
                           output_dir: Optional[str] = None,
                           template_dir: Optional[str] = None,
                           execute_tests: bool = True,
                           generate_reports: bool = True) -> Dict[str, Any]:
        """Main method to generate and execute tests
        
        Args:
            sequence_file: Path to API sequence JSON file
            postman_collections: List of Postman collection file paths
            input_directory: Directory containing input files
            output_dir: Output directory for generated tests
            template_dir: Template directory override
            execute_tests: Whether to execute generated tests
            generate_reports: Whether to generate execution reports
            
        Returns:
            Dictionary containing results and statistics
        """
        try:
            self.console.print(Panel.fit(
                "[bold blue]API Test Generator[/bold blue]\n"
                "Template-based Karate test suite generation",
                title="Starting Process"
            ))
            
            # Step 1: Parse inputs
            test_data = self._parse_inputs(sequence_file, postman_collections, input_directory)
            
            # Step 2: Generate tests
            generated_files = self._generate_tests(test_data, output_dir, template_dir)
            
            # Step 3: Execute tests (if requested)
            execution_results = []
            if execute_tests:
                execution_results = self._execute_tests(generated_files)
            
            # Step 4: Generate reports (if requested)
            report_paths = {}
            if generate_reports:
                report_paths = self._generate_reports(execution_results)
            
            # Compile results
            results = {
                "generation": self.generation_results,
                "execution": execution_results,
                "reports": report_paths,
                "summary": self._compile_summary(test_data, generated_files, execution_results)
            }
            
            self.console.print(Panel.fit(
                "[bold green]Process Completed Successfully![/bold green]",
                title="Success"
            ))
            
            return results
            
        except Exception as e:
            self.console.print(Panel.fit(
                f"[bold red]Process Failed: {e}[/bold red]",
                title="Error"
            ))
            raise
    
    def _parse_inputs(self, sequence_file: Optional[str], 
                      postman_collections: Optional[List[str]], 
                      input_directory: Optional[str]) -> Dict[str, Any]:
        """Parse input files and collections
        
        Args:
            sequence_file: Path to API sequence file
            postman_collections: List of Postman collection paths
            input_directory: Directory containing input files
            
        Returns:
            Parsed and merged test data
        """
        self.console.print("\n[bold]Step 1: Parsing Inputs[/bold]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console
        ) as progress:
            task = progress.add_task("Parsing input files...", total=None)
            
            try:
                if input_directory:
                    # Parse all files in directory
                    test_data = self.input_parser.parse_directory(input_directory)
                else:
                    # Parse individual files
                    if sequence_file:
                        self.input_parser.parse_api_sequence(sequence_file)
                    
                    if postman_collections:
                        for collection in postman_collections:
                            self.input_parser.parse_postman_collection(collection)
                    
                    # Merge parsed data
                    test_data = self.input_parser.merge_inputs()
                
                progress.update(task, description="Input parsing completed")
                return test_data
                
            except Exception as e:
                progress.update(task, description=f"Input parsing failed: {e}")
                raise InputParsingError(f"Failed to parse inputs: {e}")
    
    def _generate_tests(self, test_data: Dict[str, Any], 
                       output_dir: Optional[str], 
                       template_dir: Optional[str]) -> List[str]:
        """Generate Karate test files
        
        Args:
            test_data: Parsed test data
            output_dir: Output directory override
            template_dir: Template directory override
            
        Returns:
            List of generated feature file paths
        """
        self.console.print("\n[bold]Step 2: Generating Tests[/bold]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console
        ) as progress:
            task = progress.add_task("Generating Karate tests...", total=None)
            
            try:
                # Update output directory if specified
                if output_dir:
                    self.test_generator.output_dir = Path(output_dir)
                    self.test_generator.output_dir.mkdir(parents=True, exist_ok=True)
                
                # Update template directory if specified
                if template_dir:
                    self.test_generator.template_engine.template_dir = Path(template_dir)
                
                # Generate test suite
                generated_files = self.test_generator.generate_test_suite(test_data)
                
                # Store generation results
                self.generation_results = {
                    "files_created": len(generated_files) if isinstance(generated_files, list) else 1,
                    "total_scenarios": test_data.get("merged_scenarios", []),
                    "generation_stats": self.test_generator.get_generation_stats(),
                    "generated_files": generated_files
                }
                
                progress.update(task, description="Test generation completed")
                return generated_files if isinstance(generated_files, list) else [generated_files]
                
            except Exception as e:
                progress.update(task, description=f"Test generation failed: {e}")
                raise TemplateGenerationError(f"Failed to generate tests: {e}")
    
    def _execute_tests(self, generated_files: List[str]) -> List[Dict[str, Any]]:
        """Execute generated Karate tests
        
        Args:
            generated_files: List of generated feature file paths
            
        Returns:
            List of execution results
        """
        self.console.print("\n[bold]Step 3: Executing Tests[/bold]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console
        ) as progress:
            task = progress.add_task("Setting up test environment...", total=None)
            
            try:
                # Setup test environment
                if not self.test_executor.setup_test_environment():
                    raise TestExecutionError("Failed to setup test environment")
                
                progress.update(task, description="Executing tests...")
                
                # Execute tests
                if len(generated_files) == 1:
                    execution_results = [self.test_executor.execute_feature_file(generated_files[0])]
                else:
                    # Execute in parallel if multiple files
                    execution_results = self.test_executor.execute_parallel(generated_files)
                
                progress.update(task, description="Test execution completed")
                return execution_results
                
            except Exception as e:
                progress.update(task, description=f"Test execution failed: {e}")
                raise TestExecutionError(f"Failed to execute tests: {e}")
    
    def _generate_reports(self, execution_results: List[Dict[str, Any]]) -> Dict[str, str]:
        """Generate execution reports
        
        Args:
            execution_results: List of execution results
            
        Returns:
            Dictionary mapping format to report file path
        """
        self.console.print("\n[bold]Step 4: Generating Reports[/bold]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console
        ) as progress:
            task = progress.add_task("Generating reports...", total=None)
            
            try:
                # Get generation statistics
                generation_stats = self.test_generator.get_generation_stats()
                
                # Generate reports in all formats
                report_paths = self.report_generator.generate_all_formats(
                    execution_results, generation_stats
                )
                
                progress.update(task, description="Report generation completed")
                return report_paths
                
            except Exception as e:
                progress.update(task, description=f"Report generation failed: {e}")
                # Continue without reports rather than failing the entire process
                self.console.print(f"[yellow]Warning: Report generation failed: {e}[/yellow]")
                return {}
    
    def _compile_summary(self, test_data: Dict[str, Any], 
                        generated_files: List[str], 
                        execution_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compile summary of the entire process
        
        Args:
            test_data: Parsed test data
            generated_files: Generated feature files
            execution_results: Test execution results
            
        Returns:
            Summary dictionary
        """
        # Calculate generation summary
        generation_stats = self.test_generator.get_generation_stats()
        
        # Calculate execution summary
        execution_summary = self.test_executor.get_execution_summary()
        
        # Compile overall summary
        summary = {
            "input_parsing": {
                "api_sequences": len(test_data.get("api_sequences", [])),
                "postman_collections": len(test_data.get("postman_collections", [])),
                "merged_scenarios": len(test_data.get("merged_scenarios", []))
            },
            "generation": {
                "files_created": len(generated_files),
                "scenarios_generated": generation_stats.get("total_scenarios", 0),
                "total_steps": generation_stats.get("total_steps", 0),
                "errors": len(generation_stats.get("errors", []))
            },
            "execution": execution_summary,
            "reports": {
                "formats_generated": len(self.report_paths),
                "report_paths": self.report_paths
            }
        }
        
        return summary
    
    def display_summary(self, summary: Dict[str, Any]):
        """Display a formatted summary of results
        
        Args:
            summary: Summary dictionary
        """
        self.console.print("\n[bold]Process Summary[/bold]")
        
        # Input parsing summary
        input_table = Table(title="Input Parsing")
        input_table.add_column("Metric", style="cyan")
        input_table.add_column("Value", style="magenta")
        
        input_data = summary.get("input_parsing", {})
        input_table.add_row("API Sequences", str(input_data.get("api_sequences", 0)))
        input_table.add_row("Postman Collections", str(input_data.get("postman_collections", 0)))
        input_table.add_row("Merged Scenarios", str(input_data.get("merged_scenarios", 0)))
        
        self.console.print(input_table)
        
        # Generation summary
        gen_table = Table(title="Test Generation")
        gen_table.add_column("Metric", style="cyan")
        gen_table.add_column("Value", style="magenta")
        
        gen_data = summary.get("generation", {})
        gen_table.add_row("Files Created", str(gen_data.get("files_created", 0)))
        gen_table.add_row("Scenarios Generated", str(gen_data.get("scenarios_generated", 0)))
        gen_table.add_row("Total Steps", str(gen_data.get("total_steps", 0)))
        gen_table.add_row("Errors", str(gen_data.get("errors", 0)))
        
        self.console.print(gen_table)
        
        # Execution summary
        if summary.get("execution"):
            exec_table = Table(title="Test Execution")
            exec_table.add_column("Metric", style="cyan")
            exec_table.add_column("Value", style="magenta")
            
            exec_data = summary.get("execution", {})
            exec_table.add_row("Total Tests", str(exec_data.get("total_executions", 0)))
            exec_table.add_row("Success Rate", f"{exec_data.get('success_rate', 0):.1f}%")
            exec_table.add_row("Total Time", f"{exec_data.get('total_execution_time', 0):.2f}s")
            
            self.console.print(exec_table)
        
        # Report summary
        if summary.get("reports"):
            report_table = Table(title="Reports Generated")
            report_table.add_column("Format", style="cyan")
            report_table.add_column("Status", style="magenta")
            
            for format_type, path in summary.get("reports", {}).get("report_paths", {}).items():
                status = "✓" if path else "✗"
                report_table.add_row(format_type.upper(), status)
            
            self.console.print(report_table)
    
    def cleanup(self):
        """Clean up generated files and temporary data"""
        try:
            # Clean up test executor
            self.test_executor.cleanup_test_data()
            
            # Clean up test generator
            self.test_generator.clear_generated_files()
            
            # Clean up input parser
            self.input_parser.clear_parsed_data()
            
            self.console.print("[green]Cleanup completed successfully[/green]")
            
        except Exception as e:
            self.console.print(f"[yellow]Warning: Cleanup failed: {e}[/yellow]")


def main():
    """Main entry point for command-line usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description="API Test Generator for Karate Framework")
    parser.add_argument("--config", default="config/config.yaml", help="Configuration file path")
    parser.add_argument("--sequence", help="API sequence JSON file")
    parser.add_argument("--postman", nargs="+", help="Postman collection files")
    parser.add_argument("--input-dir", help="Input directory containing JSON files")
    parser.add_argument("--output-dir", help="Output directory for generated tests")
    parser.add_argument("--template-dir", help="Template directory override")
    parser.add_argument("--no-execute", action="store_true", help="Skip test execution")
    parser.add_argument("--no-reports", action="store_true", help="Skip report generation")
    
    args = parser.parse_args()
    
    try:
        # Initialize generator
        generator = APITestGenerator(args.config)
        
        # Run generation and execution
        results = generator.generate_and_execute(
            sequence_file=args.sequence,
            postman_collections=args.postman,
            input_directory=args.input_dir,
            output_dir=args.output_dir,
            template_dir=args.template_dir,
            execute_tests=not args.no_execute,
            generate_reports=not args.no_reports
        )
        
        # Display summary
        generator.display_summary(results["summary"])
        
        # Cleanup
        generator.cleanup()
        
    except KeyboardInterrupt:
        print("\nProcess interrupted by user")
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
