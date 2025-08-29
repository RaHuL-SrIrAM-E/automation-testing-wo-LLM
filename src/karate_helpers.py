"""
Karate-specific utility functions for the API Test Generator
"""

import re
from typing import Any, Dict, List, Optional, Union


class KarateHelpers:
    """Utility functions for Karate test generation"""
    
    @staticmethod
    def sanitize_variable_name(name: str) -> str:
        """Sanitize variable names for Karate compatibility"""
        # Remove special characters and replace with underscores
        sanitized = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Ensure it doesn't start with a number
        if sanitized and sanitized[0].isdigit():
            sanitized = f"var_{sanitized}"
        # Ensure it's not empty
        if not sanitized:
            sanitized = "var"
        return sanitized
    
    @staticmethod
    def format_json_path(path: str) -> str:
        """Format JSON path for Karate syntax"""
        # Remove leading 'response.' if present
        if path.startswith('response.'):
            path = path[9:]
        
        # Handle array access
        path = re.sub(r'\[(\d+)\]', r'[\1]', path)
        
        # Handle nested properties
        path = path.replace('.', '.')
        
        return path
    
    @staticmethod
    def generate_karate_assertion(field: str, expected_value: Any, operator: str = "==") -> str:
        """Generate Karate assertion statement"""
        field_path = KarateHelpers.format_json_path(field)
        
        if operator == "==":
            if isinstance(expected_value, str):
                if expected_value.startswith("match_pattern:"):
                    pattern = expected_value.replace("match_pattern:", "").strip()
                    return f"match response.{field_path} == '#regex {pattern}'"
                elif expected_value == "#present":
                    return f"match response.{field_path} == '#present'"
                elif expected_value == "#notpresent":
                    return f"match response.{field_path} == '#notpresent'"
                elif expected_value == "#null":
                    return f"match response.{field_path} == '#null'"
                elif expected_value == "#notnull":
                    return f"match response.{field_path} == '#notnull'"
                else:
                    return f"match response.{field_path} == '{expected_value}'"
            else:
                return f"match response.{field_path} == {expected_value}"
        
        elif operator == "!=":
            if isinstance(expected_value, str):
                return f"match response.{field_path} != '{expected_value}'"
            else:
                return f"match response.{field_path} != {expected_value}"
        
        elif operator == ">":
            return f"match response.{field_path} > {expected_value}"
        
        elif operator == "<":
            return f"match response.{field_path} < {expected_value}"
        
        elif operator == ">=":
            return f"match response.{field_path} >= {expected_value}"
        
        elif operator == "<=":
            return f"match response.{field_path} <= {expected_value}"
        
        elif operator == "contains":
            return f"match response.{field_path} contains '{expected_value}'"
        
        elif operator == "not_contains":
            return f"match response.{field_path} !contains '{expected_value}'"
        
        else:
            # Default to equality
            if isinstance(expected_value, str):
                return f"match response.{field_path} == '{expected_value}'"
            else:
                return f"match response.{field_path} == {expected_value}"
    
    @staticmethod
    def generate_header_setup(headers: Dict[str, str]) -> List[str]:
        """Generate Karate header setup statements"""
        header_statements = []
        
        for key, value in headers.items():
            if isinstance(value, str):
                # Handle dynamic values
                if value.startswith("{{") and value.endswith("}}"):
                    var_name = value[2:-2].strip()
                    header_statements.append(f"* header {key} = {var_name}")
                else:
                    header_statements.append(f"* header {key} = '{value}'")
            else:
                header_statements.append(f"* header {key} = {value}")
        
        return header_statements
    
    @staticmethod
    def generate_query_params_setup(query_params: Dict[str, Any]) -> List[str]:
        """Generate Karate query parameter setup statements"""
        param_statements = []
        
        for key, value in query_params.items():
            if isinstance(value, str):
                if value.startswith("{{") and value.endswith("}}"):
                    var_name = value[2:-2].strip()
                    param_statements.append(f"* param {key} = {var_name}")
                else:
                    param_statements.append(f"* param {key} = '{value}'")
            else:
                param_statements.append(f"* param {key} = {value}")
        
        return param_statements
    
    @staticmethod
    def generate_request_body_setup(body: Union[Dict[str, Any], str]) -> str:
        """Generate Karate request body setup statement"""
        if isinstance(body, str):
            if body.startswith("{{") and body.endswith("}}"):
                var_name = body[2:-2].strip()
                return f"* request {var_name}"
            else:
                return f"* request '{body}'"
        else:
            # Convert dict to JSON string
            import json
            return f"* request {json.dumps(body)}"
    
    @staticmethod
    def generate_data_extraction_setup(extractions: Dict[str, str]) -> List[str]:
        """Generate Karate data extraction statements"""
        extraction_statements = []
        
        for var_name, json_path in extractions.items():
            sanitized_var = KarateHelpers.sanitize_variable_name(var_name)
            formatted_path = KarateHelpers.format_json_path(json_path)
            extraction_statements.append(f"* def {sanitized_var} = response.{formatted_path}")
        
        return extraction_statements
    
    @staticmethod
    def generate_wait_statement(wait_ms: int) -> List[str]:
        """Generate Karate wait statements"""
        return [
            "* def sleep = function(millis){ java.lang.Thread.sleep(millis) }",
            f"* call sleep {wait_ms}"
        ]
    
    @staticmethod
    def generate_auth_setup(auth_config: Dict[str, Any]) -> List[str]:
        """Generate Karate authentication setup statements"""
        auth_statements = []
        
        auth_type = auth_config.get("type", "bearer").lower()
        
        if auth_type == "bearer":
            token = auth_config.get("token", "")
            if token.startswith("{{") and token.endswith("}}"):
                var_name = token[2:-2].strip()
                auth_statements.append(f"* def authToken = {var_name}")
            else:
                auth_statements.append(f"* def authToken = '{token}'")
            auth_statements.append("* header Authorization = 'Bearer ' + authToken")
        
        elif auth_type == "basic":
            username = auth_config.get("username", "")
            password = auth_config.get("password", "")
            
            if username.startswith("{{") and username.endswith("}}"):
                username_var = username[2:-2].strip()
                auth_statements.append(f"* def username = {username_var}")
            else:
                auth_statements.append(f"* def username = '{username}'")
            
            if password.startswith("{{") and password.endswith("}}"):
                password_var = password[2:-2].strip()
                auth_statements.append(f"* def password = {password_var}")
            else:
                auth_statements.append(f"* def password = '{password}'")
            
            auth_statements.append("* def auth = username + ':' + password")
            auth_statements.append("* header Authorization = 'Basic ' + java.util.Base64.getEncoder().encodeToString(auth.getBytes())")
        
        elif auth_type == "api_key":
            key_name = auth_config.get("key_name", "X-API-Key")
            key_value = auth_config.get("api_key", "")
            
            if key_value.startswith("{{") and key_value.endswith("}}"):
                var_name = key_value[2:-2].strip()
                auth_statements.append(f"* header {key_name} = {var_name}")
            else:
                auth_statements.append(f"* header {key_name} = '{key_value}'")
        
        return auth_statements
    
    @staticmethod
    def generate_karate_function(name: str, parameters: List[str], body: List[str]) -> str:
        """Generate Karate function definition"""
        param_str = ", ".join(parameters) if parameters else ""
        body_str = "\n    ".join(body)
        
        return f"""* def {name} = function({param_str}) {{
    {body_str}
}}"""
    
    @staticmethod
    def generate_karate_call(function_name: str, arguments: List[str]) -> str:
        """Generate Karate function call statement"""
        args_str = ", ".join(arguments) if arguments else ""
        return f"* call {function_name} {args_str}"
    
    @staticmethod
    def generate_karate_loop(array_var: str, loop_body: List[str]) -> str:
        """Generate Karate loop structure"""
        body_str = "\n    ".join(loop_body)
        
        return f"""* def loopResult = call read('loop_template.feature') {{
    array: {array_var},
    body: function(item) {{
        {body_str}
    }}
}}"""
    
    @staticmethod
    def generate_karate_conditional(condition: str, true_body: List[str], false_body: Optional[List[str]] = None) -> str:
        """Generate Karate conditional structure"""
        true_str = "\n    ".join(true_body)
        
        if false_body:
            false_str = "\n    ".join(false_body)
            return f"""* if ({condition}) {{
    {true_str}
}} else {{
    {false_str}
}}"""
        else:
            return f"""* if ({condition}) {{
    {true_str}
}}"""
    
    @staticmethod
    def escape_karate_string(value: str) -> str:
        """Escape special characters in Karate strings"""
        # Escape single quotes and backslashes
        escaped = value.replace("\\", "\\\\").replace("'", "\\'")
        return escaped
    
    @staticmethod
    def generate_karate_table(table_data: List[Dict[str, Any]]) -> str:
        """Generate Karate table structure"""
        if not table_data:
            return ""
        
        # Get column names from first row
        columns = list(table_data[0].keys())
        
        # Generate table header
        table_lines = ["* table data ="]
        table_lines.append("| " + " | ".join(columns) + " |")
        
        # Generate table rows
        for row in table_data:
            row_values = []
            for col in columns:
                value = row.get(col, "")
                if isinstance(value, str):
                    value = KarateHelpers.escape_karate_string(value)
                    row_values.append(f"'{value}'")
                else:
                    row_values.append(str(value))
            table_lines.append("| " + " | ".join(row_values) + " |")
        
        return "\n".join(table_lines)
