"""
Input parser for processing JSON API sequences and Postman collections
"""

import json
import os
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
from src.exceptions import InputParsingError, ValidationError
from src.validators import InputValidator


class InputParser:
    """Parses and validates JSON API sequences and Postman collections"""
    
    def __init__(self):
        self.validator = InputValidator()
        self.parsed_sequences = []
        self.parsed_collections = []
        self.merged_data = {}
    
    def parse_api_sequence(self, json_file: Union[str, Path]) -> Dict[str, Any]:
        """Parse JSON API sequence with full validation
        
        Args:
            json_file: Path to JSON file containing API sequence
            
        Returns:
            Parsed and validated API sequence data
            
        Raises:
            InputParsingError: If file cannot be parsed
            ValidationError: If data fails validation
        """
        try:
            # Read and parse JSON file
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Validate against schema
            self.validator.validate_api_sequence(data)
            
            # Validate sequence structure
            scenarios = data.get("scenarios", [])
            for scenario in scenarios:
                sequence = scenario.get("sequence", [])
                self.validator.validate_sequence_structure(sequence)
            
            # Validate base configuration
            base_config = data.get("base_config", {})
            if not self.validator.validate_url(base_config.get("base_url", "")):
                raise ValidationError("Invalid base URL in configuration")
            
            # Store parsed data
            parsed_sequence = {
                "source_file": str(json_file),
                "data": data,
                "type": "api_sequence"
            }
            self.parsed_sequences.append(parsed_sequence)
            
            return data
            
        except FileNotFoundError:
            raise InputParsingError(f"File not found: {json_file}")
        except json.JSONDecodeError as e:
            raise InputParsingError(f"Invalid JSON in file {json_file}: {e}")
        except Exception as e:
            raise InputParsingError(f"Error parsing file {json_file}: {e}")
    
    def parse_postman_collection(self, collection_file: Union[str, Path]) -> Dict[str, Any]:
        """Extract requests, variables, auth from Postman collections
        
        Args:
            collection_file: Path to Postman collection file
            
        Returns:
            Parsed Postman collection data
            
        Raises:
            InputParsingError: If file cannot be parsed
            ValidationError: If data fails validation
        """
        try:
            # Read and parse JSON file
            with open(collection_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Validate against schema
            self.validator.validate_postman_collection(data)
            
            # Extract and normalize Postman data
            normalized_data = self._normalize_postman_collection(data)
            
            # Store parsed data
            parsed_collection = {
                "source_file": str(collection_file),
                "data": normalized_data,
                "type": "postman_collection"
            }
            self.parsed_collections.append(parsed_collection)
            
            return normalized_data
            
        except FileNotFoundError:
            raise InputParsingError(f"File not found: {collection_file}")
        except json.JSONDecodeError as e:
            raise InputParsingError(f"Invalid JSON in file {collection_file}: {e}")
        except Exception as e:
            raise InputParsingError(f"Error parsing file {collection_file}: {e}")
    
    def _normalize_postman_collection(self, collection_data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize Postman collection data to internal format
        
        Args:
            collection_data: Raw Postman collection data
            
        Returns:
            Normalized collection data
        """
        normalized = {
            "name": collection_data.get("info", {}).get("name", "Unnamed Collection"),
            "description": collection_data.get("info", {}).get("description", ""),
            "variables": collection_data.get("variable", []),
            "requests": [],
            "auth": collection_data.get("auth", {})
        }
        
        # Extract requests recursively
        items = collection_data.get("item", [])
        normalized["requests"] = self._extract_postman_requests(items)
        
        return normalized
    
    def _extract_postman_requests(self, items: List[Dict[str, Any]], parent_name: str = "") -> List[Dict[str, Any]]:
        """Recursively extract requests from Postman collection items
        
        Args:
            items: List of Postman items
            parent_name: Name of parent folder
            
        Returns:
            List of extracted requests
        """
        requests = []
        
        for item in items:
            if "request" in item:
                # This is a request
                request_data = item["request"]
                request = {
                    "name": item.get("name", "Unnamed Request"),
                    "folder": parent_name,
                    "method": request_data.get("method", "GET"),
                    "url": self._extract_postman_url(request_data.get("url", {})),
                    "headers": self._extract_postman_headers(request_data.get("header", [])),
                    "body": self._extract_postman_body(request_data.get("body", {})),
                    "description": request_data.get("description", "")
                }
                requests.append(request)
            elif "item" in item:
                # This is a folder, recurse
                folder_name = item.get("name", "Unnamed Folder")
                current_parent = f"{parent_name}/{folder_name}" if parent_name else folder_name
                folder_requests = self._extract_postman_requests(item["item"], current_parent)
                requests.extend(folder_requests)
        
        return requests
    
    def _extract_postman_url(self, url_data: Union[str, Dict[str, Any]]) -> str:
        """Extract URL from Postman URL object
        
        Args:
            url_data: Postman URL data (string or object)
            
        Returns:
            Extracted URL string
        """
        if isinstance(url_data, str):
            return url_data
        
        # Handle Postman URL object
        base_url = url_data.get("raw", "")
        if not base_url:
            protocol = url_data.get("protocol", "http")
            host = url_data.get("host", [])
            port = url_data.get("port", "")
            path = url_data.get("path", [])
            
            if isinstance(host, list):
                host = ".".join(host)
            
            base_url = f"{protocol}://{host}"
            if port:
                base_url += f":{port}"
            
            if path:
                if isinstance(path, list):
                    path_str = "/".join(path)
                else:
                    path_str = str(path)
                base_url += f"/{path_str}"
        
        return base_url
    
    def _extract_postman_headers(self, headers_data: List[Dict[str, Any]]) -> Dict[str, str]:
        """Extract headers from Postman header array
        
        Args:
            headers_data: Postman headers array
            
        Returns:
            Dictionary of header key-value pairs
        """
        headers = {}
        
        for header in headers_data:
            key = header.get("key", "")
            value = header.get("value", "")
            if key:
                headers[key] = value
        
        return headers
    
    def _extract_postman_body(self, body_data: Dict[str, Any]) -> Union[Dict[str, Any], str]:
        """Extract body from Postman body object
        
        Args:
            body_data: Postman body data
            
        Returns:
            Extracted body data
        """
        mode = body_data.get("mode", "raw")
        
        if mode == "raw":
            content = body_data.get("raw", "")
            # Try to parse as JSON, fallback to string
            try:
                return json.loads(content)
            except (json.JSONDecodeError, TypeError):
                return content
        elif mode == "urlencoded":
            # Convert URL-encoded to dictionary
            urlencoded = body_data.get("urlencoded", [])
            result = {}
            for param in urlencoded:
                key = param.get("key", "")
                value = param.get("value", "")
                if key:
                    result[key] = value
            return result
        elif mode == "formdata":
            # Convert form data to dictionary
            formdata = body_data.get("formdata", [])
            result = {}
            for param in formdata:
                key = param.get("key", "")
                value = param.get("value", "")
                if key:
                    result[key] = value
            return result
        else:
            return {}
    
    def merge_inputs(self, sequences: Optional[List[Dict[str, Any]]] = None, 
                     collections: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """Combine and normalize data from multiple sources
        
        Args:
            sequences: List of API sequence data
            collections: List of Postman collection data
            
        Returns:
            Merged and normalized data
        """
        if sequences is None:
            sequences = [seq["data"] for seq in self.parsed_sequences]
        
        if collections is None:
            collections = [col["data"] for col in self.parsed_collections]
        
        merged = {
            "api_sequences": sequences,
            "postman_collections": collections,
            "global_variables": {},
            "merged_scenarios": []
        }
        
        # Extract global variables from collections
        for collection in collections:
            variables = collection.get("variables", [])
            for var in variables:
                key = var.get("key", "")
                value = var.get("value", "")
                if key:
                    merged["global_variables"][key] = value
        
        # Merge scenarios from sequences
        for sequence in sequences:
            scenarios = sequence.get("scenarios", [])
            for scenario in scenarios:
                merged_scenario = {
                    "name": scenario.get("name", ""),
                    "description": scenario.get("description", ""),
                    "sequence": scenario.get("sequence", []),
                    "source_sequence": sequence.get("name", ""),
                    "base_config": sequence.get("base_config", {})
                }
                merged["merged_scenarios"].append(merged_scenario)
        
        # Merge Postman requests as additional scenarios
        for collection in collections:
            requests = collection.get("requests", [])
            if requests:
                # Group requests by folder
                folders = {}
                for request in requests:
                    folder = request.get("folder", "Root")
                    if folder not in folders:
                        folders[folder] = []
                    folders[folder].append(request)
                
                # Create scenarios from folders
                for folder_name, folder_requests in folders.items():
                    if len(folder_requests) == 1:
                        # Single request becomes a scenario
                        request = folder_requests[0]
                        merged_scenario = {
                            "name": f"{collection['name']} - {request['name']}",
                            "description": request.get("description", ""),
                            "sequence": [{
                                "step": 1,
                                "name": request["name"],
                                "api_call": {
                                    "method": request["method"],
                                    "endpoint": request["url"],
                                    "headers": request["headers"],
                                    "body": request["body"]
                                },
                                "validations": {
                                    "status_code": 200
                                }
                            }],
                            "source_sequence": f"Postman: {collection['name']}",
                            "base_config": {"base_url": request["url"]}
                        }
                        merged["merged_scenarios"].append(merged_scenario)
                    else:
                        # Multiple requests become a multi-step scenario
                        sequence_steps = []
                        for i, request in enumerate(folder_requests, 1):
                            step = {
                                "step": i,
                                "name": request["name"],
                                "api_call": {
                                    "method": request["method"],
                                    "endpoint": request["url"],
                                    "headers": request["headers"],
                                    "body": request["body"]
                                },
                                "validations": {
                                    "status_code": 200
                                }
                            }
                            sequence_steps.append(step)
                        
                        merged_scenario = {
                            "name": f"{collection['name']} - {folder_name}",
                            "description": f"Multi-step scenario from {folder_name}",
                            "sequence": sequence_steps,
                            "source_sequence": f"Postman: {collection['name']}",
                            "base_config": {"base_url": sequence_steps[0]["api_call"]["endpoint"]}
                        }
                        merged["merged_scenarios"].append(merged_scenario)
        
        self.merged_data = merged
        return merged
    
    def validate_structure(self, data: Dict[str, Any]) -> bool:
        """Validate against JSON schema and business rules
        
        Args:
            data: Data to validate
            
        Returns:
            True if validation passes
            
        Raises:
            ValidationError: If validation fails
        """
        # Validate API sequences
        sequences = data.get("api_sequences", [])
        for sequence in sequences:
            self.validator.validate_api_sequence(sequence)
        
        # Validate merged scenarios
        scenarios = data.get("merged_scenarios", [])
        for scenario in scenarios:
            sequence = scenario.get("sequence", [])
            self.validator.validate_sequence_structure(sequence)
        
        return True
    
    def get_parsed_data(self) -> Dict[str, Any]:
        """Get all parsed data
        
        Returns:
            Dictionary containing all parsed data
        """
        return {
            "sequences": self.parsed_sequences,
            "collections": self.parsed_collections,
            "merged": self.merged_data
        }
    
    def clear_parsed_data(self):
        """Clear all parsed data"""
        self.parsed_sequences.clear()
        self.parsed_collections.clear()
        self.merged_data = {}
    
    def parse_directory(self, directory_path: Union[str, Path]) -> Dict[str, Any]:
        """Parse all JSON files in a directory
        
        Args:
            directory_path: Path to directory containing JSON files
            
        Returns:
            Dictionary of parsed data
        """
        directory = Path(directory_path)
        if not directory.exists() or not directory.is_dir():
            raise InputParsingError(f"Directory not found: {directory_path}")
        
        json_files = list(directory.glob("*.json"))
        if not json_files:
            raise InputParsingError(f"No JSON files found in directory: {directory_path}")
        
        # Parse each file
        for json_file in json_files:
            try:
                # Try to parse as API sequence first
                try:
                    self.parse_api_sequence(json_file)
                except ValidationError:
                    # If not an API sequence, try as Postman collection
                    try:
                        self.parse_postman_collection(json_file)
                    except ValidationError:
                        # Skip files that don't match either schema
                        continue
            except InputParsingError as e:
                # Log error but continue with other files
                print(f"Warning: Could not parse {json_file}: {e}")
                continue
        
        # Merge all parsed data
        return self.merge_inputs()
