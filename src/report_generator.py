"""
Report generator for creating comprehensive test execution reports
"""

import os
import json
import time
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from src.exceptions import TestExecutionError


class ReportGenerator:
    """Generates comprehensive test execution reports in multiple formats"""
    
    def __init__(self, output_dir: str = "outputs/reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Report templates and configurations
        self.report_templates = {
            "html": self._generate_html_report,
            "json": self._generate_json_report,
            "xml": self._generate_xml_report,
            "markdown": self._generate_markdown_report,
            "csv": self._generate_csv_report
        }
    
    def generate_report(self, execution_results: List[Dict[str, Any]], 
                       generation_stats: Dict[str, Any] = None,
                       format_type: str = "html") -> str:
        """Generate test execution report in specified format
        
        Args:
            execution_results: List of test execution results
            generation_stats: Test generation statistics
            format_type: Report format (html, json, xml, markdown, csv)
            
        Returns:
            Path to generated report file
        """
        try:
            if format_type.lower() not in self.report_templates:
                raise TestExecutionError(f"Unsupported report format: {format_type}")
            
            # Generate report content
            report_content = self.report_templates[format_type.lower()](
                execution_results, generation_stats
            )
            
            # Determine output filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_report_{timestamp}.{format_type.lower()}"
            output_path = self.output_dir / filename
            
            # Write report file
            if format_type.lower() == "html":
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
            else:
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
            
            return str(output_path)
            
        except Exception as e:
            raise TestExecutionError(f"Failed to generate report: {e}")
    
    def generate_all_formats(self, execution_results: List[Dict[str, Any]], 
                            generation_stats: Dict[str, Any] = None) -> Dict[str, str]:
        """Generate reports in all supported formats
        
        Args:
            execution_results: List of test execution results
            generation_stats: Test generation statistics
            
        Returns:
            Dictionary mapping format to report file path
        """
        reports = {}
        
        for format_type in self.report_templates.keys():
            try:
                report_path = self.generate_report(
                    execution_results, generation_stats, format_type
                )
                reports[format_type] = report_path
            except Exception as e:
                print(f"Warning: Failed to generate {format_type} report: {e}")
        
        return reports
    
    def _generate_html_report(self, execution_results: List[Dict[str, Any]], 
                             generation_stats: Dict[str, Any] = None) -> str:
        """Generate HTML report
        
        Args:
            execution_results: List of test execution results
            generation_stats: Test generation statistics
            
        Returns:
            HTML report content
        """
        # Calculate summary statistics
        summary = self._calculate_summary(execution_results)
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Karate Test Execution Report</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            border-bottom: 2px solid #007bff;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .summary-card {{
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #007bff;
        }}
        .summary-card.success {{
            border-left-color: #28a745;
        }}
        .summary-card.failure {{
            border-left-color: #dc3545;
        }}
        .summary-card.warning {{
            border-left-color: #ffc107;
        }}
        .summary-number {{
            font-size: 2em;
            font-weight: bold;
            color: #007bff;
        }}
        .summary-label {{
            color: #6c757d;
            margin-top: 5px;
        }}
        .results-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        .results-table th,
        .results-table td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #dee2e6;
        }}
        .results-table th {{
            background-color: #007bff;
            color: white;
        }}
        .status-passed {{
            color: #28a745;
            font-weight: bold;
        }}
        .status-failed {{
            color: #dc3545;
            font-weight: bold;
        }}
        .status-error {{
            color: #dc3545;
            font-weight: bold;
        }}
        .timestamp {{
            color: #6c757d;
            font-size: 0.9em;
        }}
        .generation-stats {{
            background-color: #e9ecef;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Karate Test Execution Report</h1>
            <p class="timestamp">Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
        
        <div class="summary">
            <div class="summary-card success">
                <div class="summary-number">{summary['total_tests']}</div>
                <div class="summary-label">Total Tests</div>
            </div>
            <div class="summary-card success">
                <div class="summary-number">{summary['passed']}</div>
                <div class="summary-label">Passed</div>
            </div>
            <div class="summary-card failure">
                <div class="summary-number">{summary['failed']}</div>
                <div class="summary-label">Failed</div>
            </div>
            <div class="summary-card warning">
                <div class="summary-number">{summary['success_rate']:.1f}%</div>
                <div class="summary-label">Success Rate</div>
            </div>
            <div class="summary-card">
                <div class="summary-number">{summary['total_time']:.2f}s</div>
                <div class="summary-label">Total Time</div>
            </div>
            <div class="summary-card">
                <div class="summary-number">{summary['avg_time']:.2f}s</div>
                <div class="summary-label">Avg Time</div>
            </div>
        </div>
        
        {self._generate_generation_stats_html(generation_stats)}
        
        <h2>Test Results</h2>
        <table class="results-table">
            <thead>
                <tr>
                    <th>Feature File</th>
                    <th>Status</th>
                    <th>Execution Time</th>
                    <th>Test Count</th>
                    <th>Details</th>
                </tr>
            </thead>
            <tbody>
                {self._generate_results_table_rows(execution_results)}
            </tbody>
        </table>
        
        <div class="footer">
            <p class="timestamp">Report generated by Karate Test Generator</p>
        </div>
    </div>
</body>
</html>
        """
        
        return html_content
    
    def _generate_generation_stats_html(self, generation_stats: Dict[str, Any]) -> str:
        """Generate HTML for generation statistics
        
        Args:
            generation_stats: Generation statistics
            
        Returns:
            HTML content for generation stats
        """
        if not generation_stats:
            return ""
        
        return f"""
        <div class="generation-stats">
            <h3>Test Generation Statistics</h3>
            <p><strong>Files Generated:</strong> {generation_stats.get('total_files', 0)}</p>
            <p><strong>Scenarios Generated:</strong> {generation_stats.get('total_scenarios', 0)}</p>
            <p><strong>Total Steps:</strong> {generation_stats.get('total_steps', 0)}</p>
            {f'<p><strong>Errors:</strong> {len(generation_stats.get("errors", []))}</p>' if generation_stats.get("errors") else ""}
        </div>
        """
    
    def _generate_results_table_rows(self, execution_results: List[Dict[str, Any]]) -> str:
        """Generate HTML table rows for results
        
        Args:
            execution_results: List of execution results
            
        Returns:
            HTML table rows
        """
        rows = ""
        
        for result in execution_results:
            status_class = f"status-{result.get('status', 'unknown').lower()}"
            status_text = result.get('status', 'UNKNOWN')
            
            rows += f"""
                <tr>
                    <td>{result.get('feature_file', 'Unknown')}</td>
                    <td class="{status_class}">{status_text}</td>
                    <td>{result.get('execution_time', 0):.2f}s</td>
                    <td>{len(result.get('test_results', []))}</td>
                    <td>{self._generate_details_cell(result)}</td>
                </tr>
            """
        
        return rows
    
    def _generate_details_cell(self, result: Dict[str, Any]) -> str:
        """Generate details cell content for result
        
        Args:
            result: Execution result
            
        Returns:
            Details cell HTML content
        """
        details = []
        
        if result.get('error'):
            details.append(f"<strong>Error:</strong> {result['error']}")
        
        test_results = result.get('test_results', [])
        if test_results:
            details.append(f"<strong>Tests:</strong> {len(test_results)}")
            
            failed_tests = [t for t in test_results if t.get('status') == 'FAILED']
            if failed_tests:
                details.append(f"<strong>Failed:</strong> {len(failed_tests)}")
        
        return "<br>".join(details) if details else "No details"
    
    def _generate_json_report(self, execution_results: List[Dict[str, Any]], 
                             generation_stats: Dict[str, Any] = None) -> str:
        """Generate JSON report
        
        Args:
            execution_results: List of test execution results
            generation_stats: Test generation statistics
            
        Returns:
            JSON report content
        """
        summary = self._calculate_summary(execution_results)
        
        report_data = {
            "report_metadata": {
                "generated_at": datetime.now().isoformat(),
                "format": "json",
                "version": "1.0"
            },
            "summary": summary,
            "generation_stats": generation_stats or {},
            "execution_results": execution_results
        }
        
        return json.dumps(report_data, indent=2, ensure_ascii=False)
    
    def _generate_xml_report(self, execution_results: List[Dict[str, Any]], 
                            generation_stats: Dict[str, Any] = None) -> str:
        """Generate XML report
        
        Args:
            execution_results: List of test execution results
            generation_stats: Test generation statistics
            
        Returns:
            XML report content
        """
        summary = self._calculate_summary(execution_results)
        
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<TestReport>
    <Metadata>
        <GeneratedAt>{datetime.now().isoformat()}</GeneratedAt>
        <Format>xml</Format>
        <Version>1.0</Version>
    </Metadata>
    
    <Summary>
        <TotalTests>{summary['total_tests']}</TotalTests>
        <Passed>{summary['passed']}</Passed>
        <Failed>{summary['failed']}</Failed>
        <SuccessRate>{summary['success_rate']:.2f}</SuccessRate>
        <TotalTime>{summary['total_time']:.2f}</TotalTime>
        <AverageTime>{summary['avg_time']:.2f}</AverageTime>
    </Summary>
    
    <GenerationStats>
        <TotalFiles>{generation_stats.get('total_files', 0) if generation_stats else 0}</TotalFiles>
        <TotalScenarios>{generation_stats.get('total_scenarios', 0) if generation_stats else 0}</TotalScenarios>
        <TotalSteps>{generation_stats.get('total_steps', 0) if generation_stats else 0}</TotalSteps>
    </GenerationStats>
    
    <ExecutionResults>
        {self._generate_xml_execution_results(execution_results)}
    </ExecutionResults>
</TestReport>"""
        
        return xml_content
    
    def _generate_xml_execution_results(self, execution_results: List[Dict[str, Any]]) -> str:
        """Generate XML content for execution results
        
        Args:
            execution_results: List of execution results
            
        Returns:
            XML content for execution results
        """
        xml_content = ""
        
        for result in execution_results:
            xml_content += f"""
        <ExecutionResult>
            <FeatureFile>{result.get('feature_file', 'Unknown')}</FeatureFile>
            <Status>{result.get('status', 'UNKNOWN')}</Status>
            <ExecutionTime>{result.get('execution_time', 0):.2f}</ExecutionTime>
            <TestCount>{len(result.get('test_results', []))}</TestCount>
            {f'<Error>{result.get("error", "")}</Error>' if result.get('error') else ''}
        </ExecutionResult>"""
        
        return xml_content
    
    def _generate_markdown_report(self, execution_results: List[Dict[str, Any]], 
                                 generation_stats: Dict[str, Any] = None) -> str:
        """Generate Markdown report
        
        Args:
            execution_results: List of test execution results
            generation_stats: Test generation statistics
            
        Returns:
            Markdown report content
        """
        summary = self._calculate_summary(execution_results)
        
        markdown_content = f"""# Karate Test Execution Report

**Generated on:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Summary

| Metric | Value |
|--------|-------|
| Total Tests | {summary['total_tests']} |
| Passed | {summary['passed']} |
| Failed | {summary['failed']} |
| Success Rate | {summary['success_rate']:.1f}% |
| Total Time | {summary['total_time']:.2f}s |
| Average Time | {summary['avg_time']:.2f}s |

## Generation Statistics

{self._generate_markdown_generation_stats(generation_stats)}

## Test Results

| Feature File | Status | Execution Time | Test Count | Details |
|--------------|--------|----------------|------------|---------|
{self._generate_markdown_results_table(execution_results)}

---
*Report generated by Karate Test Generator*
"""
        
        return markdown_content
    
    def _generate_markdown_generation_stats(self, generation_stats: Dict[str, Any]) -> str:
        """Generate Markdown for generation statistics
        
        Args:
            generation_stats: Generation statistics
            
        Returns:
            Markdown content for generation stats
        """
        if not generation_stats:
            return "No generation statistics available."
        
        stats = []
        stats.append(f"- **Files Generated:** {generation_stats.get('total_files', 0)}")
        stats.append(f"- **Scenarios Generated:** {generation_stats.get('total_scenarios', 0)}")
        stats.append(f"- **Total Steps:** {generation_stats.get('total_steps', 0)}")
        
        if generation_stats.get('errors'):
            stats.append(f"- **Errors:** {len(generation_stats['errors'])}")
        
        return "\n".join(stats)
    
    def _generate_markdown_results_table(self, execution_results: List[Dict[str, Any]]) -> str:
        """Generate Markdown table for results
        
        Args:
            execution_results: List of execution results
            
        Returns:
            Markdown table content
        """
        rows = []
        
        for result in execution_results:
            status = result.get('status', 'UNKNOWN')
            feature_file = result.get('feature_file', 'Unknown')
            execution_time = f"{result.get('execution_time', 0):.2f}s"
            test_count = len(result.get('test_results', []))
            
            details = []
            if result.get('error'):
                details.append(f"Error: {result['error']}")
            
            details_text = "; ".join(details) if details else "No details"
            
            rows.append(f"| {feature_file} | {status} | {execution_time} | {test_count} | {details_text} |")
        
        return "\n".join(rows)
    
    def _generate_csv_report(self, execution_results: List[Dict[str, Any]], 
                            generation_stats: Dict[str, Any] = None) -> str:
        """Generate CSV report
        
        Args:
            execution_results: List of test execution results
            generation_stats: Test generation statistics
            
        Returns:
            CSV report content
        """
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write summary
        summary = self._calculate_summary(execution_results)
        writer.writerow(["Summary"])
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Total Tests", summary['total_tests']])
        writer.writerow(["Passed", summary['passed']])
        writer.writerow(["Failed", summary['failed']])
        writer.writerow(["Success Rate", f"{summary['success_rate']:.1f}%"])
        writer.writerow(["Total Time", f"{summary['total_time']:.2f}s"])
        writer.writerow(["Average Time", f"{summary['avg_time']:.2f}s"])
        writer.writerow([])
        
        # Write generation stats
        if generation_stats:
            writer.writerow(["Generation Statistics"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Files Generated", generation_stats.get('total_files', 0)])
            writer.writerow(["Scenarios Generated", generation_stats.get('total_scenarios', 0)])
            writer.writerow(["Total Steps", generation_stats.get('total_steps', 0)])
            writer.writerow([])
        
        # Write execution results
        writer.writerow(["Execution Results"])
        writer.writerow(["Feature File", "Status", "Execution Time", "Test Count", "Error"])
        
        for result in execution_results:
            writer.writerow([
                result.get('feature_file', 'Unknown'),
                result.get('status', 'UNKNOWN'),
                f"{result.get('execution_time', 0):.2f}s",
                len(result.get('test_results', [])),
                result.get('error', '')
            ])
        
        return output.getvalue()
    
    def _calculate_summary(self, execution_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate summary statistics from execution results
        
        Args:
            execution_results: List of execution results
            
        Returns:
            Summary statistics dictionary
        """
        if not execution_results:
            return {
                'total_tests': 0,
                'passed': 0,
                'failed': 0,
                'success_rate': 0.0,
                'total_time': 0.0,
                'avg_time': 0.0
            }
        
        total_tests = len(execution_results)
        passed = sum(1 for r in execution_results if r.get('status') == 'PASSED')
        failed = sum(1 for r in execution_results if r.get('status') in ['FAILED', 'ERROR'])
        total_time = sum(r.get('execution_time', 0) for r in execution_results)
        
        success_rate = (passed / total_tests) * 100 if total_tests > 0 else 0
        avg_time = total_time / total_tests if total_tests > 0 else 0
        
        return {
            'total_tests': total_tests,
            'passed': passed,
            'failed': failed,
            'success_rate': success_rate,
            'total_time': total_time,
            'avg_time': avg_time
        }
    
    def get_available_formats(self) -> List[str]:
        """Get list of available report formats
        
        Returns:
            List of supported format names
        """
        return list(self.report_templates.keys())
    
    def cleanup_old_reports(self, max_age_days: int = 30):
        """Clean up old report files
        
        Args:
            max_age_days: Maximum age of reports to keep in days
        """
        try:
            current_time = time.time()
            max_age_seconds = max_age_days * 24 * 60 * 60
            
            for report_file in self.output_dir.glob("*"):
                if report_file.is_file():
                    file_age = current_time - report_file.stat().st_mtime
                    if file_age > max_age_seconds:
                        report_file.unlink()
                        
        except Exception as e:
            print(f"Warning: Failed to cleanup old reports: {e}")
