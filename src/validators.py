"""
Input validation utilities for the API Test Generator
"""

import json
import re
from typing import Dict, Any, List
from jsonschema import validate, ValidationError as JSONSchemaValidationError
from .exceptions import ValidationError


class InputValidator:
    """Validates input data structures and formats"""
    
    # JSON Schema for API sequence validation
    API_SEQUENCE_SCHEMA = {
        "type": "object",
        "required": ["name", "description", "base_config", "scenarios"],
        "properties": {
            "name": {"type": "string"},
            "description": {"type": "string"},
            "base_config": {
                "type": "object",
                "required": ["base_url"],
                "properties": {
                    "base_url": {"type": "string", "format": "uri"},
                    "timeout": {"type": "integer", "minimum": 1000},
                    "auth": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string", "enum": ["bearer", "basic", "api_key"]},
                            "token": {"type": "string"},
                            "username": {"type": "string"},
                            "password": {"type": "string"},
                            "api_key": {"type": "string"}
                        }
                    }
                }
            },
            "scenarios": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["name", "description", "sequence"],
                    "properties": {
                        "name": {"type": "string"},
                        "description": {"type": "string"},
                        "sequence": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["step", "name", "api_call"],
                                "properties": {
                                    "step": {"type": "integer", "minimum": 1},
                                    "name": {"type": "string"},
                                    "api_call": {
                                        "type": "object",
                                        "required": ["method", "endpoint"],
                                        "properties": {
                                            "method": {"type": "string", "enum": ["GET", "POST", "PUT", "DELETE", "PATCH"]},
                                            "endpoint": {"type": "string"},
                                            "headers": {"type": "object"},
                                            "body": {"type": "object"},
                                            "query_params": {"type": "object"}
                                        }
                                    },
                                    "validations": {
                                        "type": "object",
                                        "properties": {
                                            "status_code": {"type": "integer"},
                                            "response_time_ms": {"type": "string"},
                                            "response_body": {
                                                "type": "object",
                                                "properties": {
                                                    "required_fields": {"type": "array", "items": {"type": "string"}},
                                                    "field_validations": {"type": "object"}
                                                }
                                            }
                                        }
                                    },
                                    "data_extraction": {"type": "object"},
                                    "wait_after": {"type": "integer"}
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    
    # JSON Schema for Postman collection validation
    POSTMAN_COLLECTION_SCHEMA = {
        "type": "object",
        "required": ["info", "item"],
        "properties": {
            "info": {
                "type": "object",
                "required": ["name"],
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"}
                }
            },
            "item": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "request": {
                            "type": "object",
                            "properties": {
                                "method": {"type": "string"},
                                "header": {"type": "array"},
                                "body": {"type": "object"},
                                "url": {"type": "object"}
                            }
                        }
                    }
                }
            }
        }
    }
    
    @classmethod
    def validate_api_sequence(cls, data: Dict[str, Any]) -> bool:
        """Validate API sequence against JSON schema"""
        try:
            validate(instance=data, schema=cls.API_SEQUENCE_SCHEMA)
            return True
        except JSONSchemaValidationError as e:
            raise ValidationError(f"API sequence validation failed: {e.message}")
    
    @classmethod
    def validate_postman_collection(cls, data: Dict[str, Any]) -> bool:
        """Validate Postman collection against JSON schema"""
        try:
            validate(instance=data, schema=cls.POSTMAN_COLLECTION_SCHEMA)
            return True
        except JSONSchemaValidationError as e:
            raise ValidationError(f"Postman collection validation failed: {e.message}")
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL format"""
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        return bool(url_pattern.match(url))
    
    @staticmethod
    def validate_http_method(method: str) -> bool:
        """Validate HTTP method"""
        valid_methods = ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]
        return method.upper() in valid_methods
    
    @staticmethod
    def validate_status_code(status_code: int) -> bool:
        """Validate HTTP status code"""
        return 100 <= status_code <= 599
    
    @staticmethod
    def validate_json_structure(data: Any) -> bool:
        """Validate that data can be serialized to JSON"""
        try:
            json.dumps(data)
            return True
        except (TypeError, ValueError):
            return False
    
    @classmethod
    def validate_sequence_structure(cls, sequence: List[Dict[str, Any]]) -> bool:
        """Validate the structure of API sequence steps"""
        if not sequence:
            raise ValidationError("API sequence cannot be empty")
        
        step_numbers = []
        for step in sequence:
            if not isinstance(step, dict):
                raise ValidationError("Each step must be a dictionary")
            
            if "step" not in step or "name" not in step or "api_call" not in step:
                raise ValidationError("Each step must contain 'step', 'name', and 'api_call'")
            
            step_num = step.get("step")
            if not isinstance(step_num, int) or step_num < 1:
                raise ValidationError("Step number must be a positive integer")
            
            if step_num in step_numbers:
                raise ValidationError(f"Duplicate step number: {step_num}")
            
            step_numbers.append(step_num)
            
            # Validate API call structure
            api_call = step.get("api_call", {})
            if not cls.validate_http_method(api_call.get("method", "")):
                raise ValidationError(f"Invalid HTTP method in step {step_num}")
            
            if not api_call.get("endpoint"):
                raise ValidationError(f"Missing endpoint in step {step_num}")
        
        # Check if steps are sequential
        step_numbers.sort()
        if step_numbers != list(range(1, len(step_numbers) + 1)):
            raise ValidationError("Step numbers must be sequential starting from 1")
        
        return True
