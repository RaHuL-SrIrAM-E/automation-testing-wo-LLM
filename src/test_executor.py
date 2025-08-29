"""
Test executor for running generated Karate tests
"""

import os
import subprocess
import time
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from src.exceptions import TestExecutionError


class KarateTestExecutor:
    """Executes generated Karate tests and manages test environment"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.java_home = self.config.get("karate", {}).get("java_home", "/usr/lib/jvm/java-11-openjdk")
        self.maven_cmd = self.config.get("karate", {}).get("maven_cmd", "mvn test")
        self.test_timeout = self.config.get("karate", {}).get("test_timeout", 300)
        self.parallel_execution = self.config.get("karate", {}).get("parallel_execution", True)
        self.max_threads = self.config.get("karate", {}).get("max_threads", 3)
        
        # Execution results
        self.execution_results = []
        self.execution_stats = {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "total_time": 0,
            "errors": []
        }
    
    def setup_test_environment(self) -> bool:
        """Prepare Java/Maven environment for Karate
        
        Returns:
            True if setup successful, False otherwise
        """
        try:
            # Check Java installation
            if not self._check_java_installation():
                raise TestExecutionError("Java installation not found or invalid")
            
            # Check Maven installation
            if not self._check_maven_installation():
                raise TestExecutionError("Maven installation not found or invalid")
            
            # Check Karate dependencies
            if not self._check_karate_dependencies():
                raise TestExecutionError("Karate dependencies not found")
            
            return True
            
        except Exception as e:
            self.execution_stats["errors"].append(f"Environment setup failed: {e}")
            return False
    
    def _check_java_installation(self) -> bool:
        """Check if Java is properly installed
        
        Returns:
            True if Java is available, False otherwise
        """
        try:
            # Check JAVA_HOME
            if self.java_home and os.path.exists(self.java_home):
                java_bin = os.path.join(self.java_home, "bin", "java")
                if os.path.exists(java_bin):
                    return True
            
            # Try to find Java in PATH
            result = subprocess.run(["java", "-version"], 
                                  capture_output=True, text=True, timeout=10)
            return result.returncode == 0
            
        except Exception:
            return False
    
    def _check_maven_installation(self) -> bool:
        """Check if Maven is properly installed
        
        Returns:
            True if Maven is available, False otherwise
        """
        try:
            result = subprocess.run(["mvn", "--version"], 
                                  capture_output=True, text=True, timeout=10)
            return result.returncode == 0
            
        except Exception:
            return False
    
    def _check_karate_dependencies(self) -> bool:
        """Check if Karate dependencies are available
        
        Returns:
            True if dependencies are available, False otherwise
        """
        try:
            # Check for pom.xml in current directory
            if os.path.exists("pom.xml"):
                return True
            
            # Check if Karate JAR is available
            karate_jar = self._find_karate_jar()
            if karate_jar:
                return True
            
            return False
            
        except Exception:
            return False
    
    def _find_karate_jar(self) -> Optional[str]:
        """Find Karate JAR file in common locations
        
        Returns:
            Path to Karate JAR if found, None otherwise
        """
        common_paths = [
            "target/dependency/karate-core.jar",
            "lib/karate-core.jar",
            ".m2/repository/com/intuit/karate/karate-core"
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def execute_feature_file(self, feature_path: Union[str, Path]) -> Dict[str, Any]:
        """Run single Karate feature file
        
        Args:
            feature_path: Path to Karate feature file
            
        Returns:
            Execution results dictionary
        """
        try:
            feature_path = Path(feature_path)
            if not feature_path.exists():
                raise TestExecutionError(f"Feature file not found: {feature_path}")
            
            # Prepare execution command
            command = self._prepare_execution_command(feature_path)
            
            # Execute test
            start_time = time.time()
            result = self._execute_command(command)
            execution_time = time.time() - start_time
            
            # Parse results
            execution_result = self._parse_execution_result(result, feature_path, execution_time)
            
            # Update statistics
            self._update_execution_stats(execution_result)
            self.execution_results.append(execution_result)
            
            return execution_result
            
        except Exception as e:
            error_result = {
                "feature_file": str(feature_path),
                "status": "ERROR",
                "execution_time": 0,
                "error": str(e),
                "output": "",
                "test_results": []
            }
            
            self.execution_stats["errors"].append(f"Execution failed for {feature_path}: {e}")
            self.execution_results.append(error_result)
            
            return error_result
    
    def _prepare_execution_command(self, feature_path: Path) -> List[str]:
        """Prepare command for executing Karate test
        
        Args:
            feature_path: Path to feature file
            
        Returns:
            List of command arguments
        """
        # Check if we have a pom.xml for Maven execution
        if os.path.exists("pom.xml"):
            # Maven execution
            command = ["mvn", "test", "-Dtest=" + feature_path.stem]
            
            if self.parallel_execution:
                command.extend(["-Dparallel", "methods", f"-Dthreads={self.max_threads}"])
            
            return command
        else:
            # Direct Java execution
            karate_jar = self._find_karate_jar()
            if not karate_jar:
                raise TestExecutionError("No Karate JAR found and no pom.xml available")
            
            command = [
                "java", "-cp", karate_jar,
                "com.intuit.karate.Main",
                str(feature_path)
            ]
            
            return command
    
    def _execute_command(self, command: List[str]) -> subprocess.CompletedProcess:
        """Execute command and capture output
        
        Args:
            command: Command to execute
            
        Returns:
            Completed process result
        """
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.test_timeout,
                cwd=os.getcwd()
            )
            return result
            
        except subprocess.TimeoutExpired:
            raise TestExecutionError(f"Test execution timed out after {self.test_timeout} seconds")
        except Exception as e:
            raise TestExecutionError(f"Command execution failed: {e}")
    
    def _parse_execution_result(self, result: subprocess.CompletedProcess, 
                               feature_path: Path, execution_time: float) -> Dict[str, Any]:
        """Parse execution result and extract test information
        
        Args:
            result: Completed process result
            result: Path to feature file
            execution_time: Execution time in seconds
            
        Returns:
            Parsed execution result
        """
        execution_result = {
            "feature_file": str(feature_path),
            "status": "UNKNOWN",
            "execution_time": execution_time,
            "return_code": result.returncode,
            "output": result.stdout,
            "error_output": result.stderr,
            "test_results": []
        }
        
        # Determine status based on return code
        if result.returncode == 0:
            execution_result["status"] = "PASSED"
        else:
            execution_result["status"] = "FAILED"
        
        # Parse test results from output
        test_results = self._extract_test_results(result.stdout)
        execution_result["test_results"] = test_results
        
        return execution_result
    
    def _extract_test_results(self, output: str) -> List[Dict[str, Any]]:
        """Extract individual test results from execution output
        
        Args:
            output: Execution output string
            
        Returns:
            List of test result dictionaries
        """
        test_results = []
        
        # Parse Karate output for test results
        lines = output.split('\n')
        current_test = None
        
        for line in lines:
            line = line.strip()
            
            # Look for test start indicators
            if "Scenario:" in line:
                if current_test:
                    test_results.append(current_test)
                
                current_test = {
                    "name": line.replace("Scenario:", "").strip(),
                    "status": "UNKNOWN",
                    "steps": [],
                    "error": None
                }
            
            # Look for step results
            elif current_test and line.startswith("*"):
                step = {
                    "step": line,
                    "status": "PASSED"  # Default to passed
                }
                current_test["steps"].append(step)
            
            # Look for error indicators
            elif current_test and ("FAILED" in line or "ERROR" in line):
                current_test["status"] = "FAILED"
                current_test["error"] = line
        
        # Add the last test if exists
        if current_test:
            test_results.append(current_test)
        
        return test_results
    
    def execute_test_suite(self, feature_directory: Union[str, Path]) -> List[Dict[str, Any]]:
        """Run all feature files in directory
        
        Args:
            feature_directory: Directory containing feature files
            
        Returns:
            List of execution results
        """
        feature_dir = Path(feature_directory)
        if not feature_dir.exists() or not feature_dir.is_dir():
            raise TestExecutionError(f"Feature directory not found: {feature_directory}")
        
        # Find all feature files
        feature_files = list(feature_dir.glob("*.feature"))
        if not feature_files:
            raise TestExecutionError(f"No feature files found in {feature_directory}")
        
        # Execute each feature file
        results = []
        for feature_file in feature_files:
            result = self.execute_feature_file(feature_file)
            results.append(result)
        
        return results
    
    def execute_parallel(self, feature_files: List[Union[str, Path]], 
                        max_workers: Optional[int] = None) -> List[Dict[str, Any]]:
        """Execute multiple feature files in parallel
        
        Args:
            feature_files: List of feature file paths
            max_workers: Maximum number of parallel workers
            
        Returns:
            List of execution results
        """
        if max_workers is None:
            max_workers = self.max_threads
        
        try:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            
            results = []
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # Submit all feature files for execution
                future_to_file = {
                    executor.submit(self.execute_feature_file, feature_file): feature_file
                    for feature_file in feature_files
                }
                
                # Collect results as they complete
                for future in as_completed(future_to_file):
                    feature_file = future_to_file[future]
                    try:
                        result = future.result()
                        results.append(result)
                    except Exception as e:
                        error_result = {
                            "feature_file": str(feature_file),
                            "status": "ERROR",
                            "execution_time": 0,
                            "error": str(e),
                            "output": "",
                            "test_results": []
                        }
                        results.append(error_result)
            
            return results
            
        except ImportError:
            # Fallback to sequential execution if concurrent.futures not available
            self.execution_stats["errors"].append("Parallel execution not available, falling back to sequential")
            return [self.execute_feature_file(f) for f in feature_files]
    
    def _update_execution_stats(self, execution_result: Dict[str, Any]):
        """Update execution statistics with result
        
        Args:
            execution_result: Execution result to process
        """
        self.execution_stats["total_tests"] += 1
        self.execution_stats["total_time"] += execution_result.get("execution_time", 0)
        
        status = execution_result.get("status", "UNKNOWN")
        if status == "PASSED":
            self.execution_stats["passed"] += 1
        elif status == "FAILED":
            self.execution_stats["failed"] += 1
        elif status == "SKIPPED":
            self.execution_stats["skipped"] += 1
    
    def parse_results(self, output: str) -> Dict[str, Any]:
        """Parse Karate execution results from output
        
        Args:
            output: Execution output string
            
        Returns:
            Parsed results dictionary
        """
        # This method can be extended to parse different output formats
        # For now, return basic parsing
        return {
            "raw_output": output,
            "lines": output.split('\n'),
            "has_errors": "FAILED" in output or "ERROR" in output,
            "has_warnings": "WARNING" in output
        }
    
    def cleanup_test_data(self):
        """Clean up generated files and test data"""
        try:
            # Clean up temporary files
            temp_files = [
                "target/karate-reports",
                "target/surefire-reports",
                "target/test-classes"
            ]
            
            for temp_path in temp_files:
                if os.path.exists(temp_path):
                    import shutil
                    shutil.rmtree(temp_path)
            
            # Reset execution state
            self.execution_results.clear()
            self.execution_stats = {
                "total_tests": 0,
                "passed": 0,
                "failed": 0,
                "skipped": 0,
                "total_time": 0,
                "errors": []
            }
            
        except Exception as e:
            self.execution_stats["errors"].append(f"Cleanup failed: {e}")
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of all executions
        
        Returns:
            Execution summary dictionary
        """
        if not self.execution_results:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "average_execution_time": 0.0,
                "status_breakdown": {}
            }
        
        total_executions = len(self.execution_results)
        successful = sum(1 for r in self.execution_results if r.get("status") == "PASSED")
        success_rate = (successful / total_executions) * 100 if total_executions > 0 else 0
        
        total_time = sum(r.get("execution_time", 0) for r in self.execution_results)
        average_time = total_time / total_executions if total_executions > 0 else 0
        
        status_breakdown = {}
        for result in self.execution_results:
            status = result.get("status", "UNKNOWN")
            status_breakdown[status] = status_breakdown.get(status, 0) + 1
        
        return {
            "total_executions": total_executions,
            "success_rate": round(success_rate, 2),
            "average_execution_time": round(average_time, 2),
            "status_breakdown": status_breakdown,
            "total_execution_time": round(total_time, 2)
        }
    
    def export_results(self, output_file: str, format_type: str = "json") -> str:
        """Export execution results to file
        
        Args:
            output_file: Output file path
            format_type: Export format (json, xml, csv)
            
        Returns:
            Path to exported file
        """
        try:
            if format_type.lower() == "json":
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump({
                        "execution_results": self.execution_results,
                        "execution_stats": self.execution_stats,
                        "summary": self.get_execution_summary()
                    }, f, indent=2, ensure_ascii=False)
            
            elif format_type.lower() == "xml":
                self._export_results_xml(output_file)
            
            elif format_type.lower() == "csv":
                self._export_results_csv(output_file)
            
            else:
                raise TestExecutionError(f"Unsupported export format: {format_type}")
            
            return output_file
            
        except Exception as e:
            raise TestExecutionError(f"Failed to export results: {e}")
    
    def _export_results_xml(self, output_file: str):
        """Export results in XML format"""
        root = ET.Element("TestExecutionResults")
        
        # Add summary
        summary = ET.SubElement(root, "Summary")
        summary_stats = self.get_execution_summary()
        for key, value in summary_stats.items():
            summary.set(key, str(value))
        
        # Add execution results
        results_elem = ET.SubElement(root, "ExecutionResults")
        for result in self.execution_results:
            result_elem = ET.SubElement(results_elem, "ExecutionResult")
            for key, value in result.items():
                if key != "test_results":
                    result_elem.set(key, str(value))
        
        # Write XML file
        tree = ET.ElementTree(root)
        tree.write(output_file, encoding='utf-8', xml_declaration=True)
    
    def _export_results_csv(self, output_file: str):
        """Export results in CSV format"""
        import csv
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow([
                "Feature File", "Status", "Execution Time", "Return Code", "Error"
            ])
            
            # Write data
            for result in self.execution_results:
                writer.writerow([
                    result.get("feature_file", ""),
                    result.get("status", ""),
                    result.get("execution_time", 0),
                    result.get("return_code", 0),
                    result.get("error", "")
                ])
