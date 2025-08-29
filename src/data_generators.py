"""
Test data generation utilities for the API Test Generator
"""

import uuid
import time
import random
import string
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional


class TestDataGenerator:
    """Generates various types of test data for API testing"""
    
    @staticmethod
    def generate_uuid() -> str:
        """Generate UUID for test data"""
        return str(uuid.uuid4())
    
    @staticmethod
    def generate_timestamp(format_type: str = "iso") -> str:
        """Generate timestamp in various formats
        
        Args:
            format_type: Type of timestamp format ('iso', 'unix', 'custom')
        """
        now = datetime.now()
        
        if format_type == "iso":
            return now.isoformat()
        elif format_type == "unix":
            return str(int(now.timestamp()))
        elif format_type == "custom":
            return now.strftime("%Y-%m-%d %H:%M:%S")
        else:
            return now.isoformat()
    
    @staticmethod
    def generate_future_timestamp(days_ahead: int = 1) -> str:
        """Generate future timestamp for testing expiration scenarios"""
        future_date = datetime.now() + timedelta(days=days_ahead)
        return future_date.isoformat()
    
    @staticmethod
    def generate_random_email(domain: str = "test.com") -> str:
        """Generate random email addresses"""
        username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        return f"{username}@{domain}"
    
    @staticmethod
    def generate_random_string(length: int = 10, include_special: bool = False) -> str:
        """Generate random string of specified length"""
        chars = string.ascii_letters + string.digits
        if include_special:
            chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"
        return ''.join(random.choices(chars, k=length))
    
    @staticmethod
    def generate_random_number(min_val: int = 1, max_val: int = 1000) -> int:
        """Generate random integer within range"""
        return random.randint(min_val, max_val)
    
    @staticmethod
    def generate_random_float(min_val: float = 0.0, max_val: float = 1000.0, decimals: int = 2) -> float:
        """Generate random float within range"""
        value = random.uniform(min_val, max_val)
        return round(value, decimals)
    
    @staticmethod
    def generate_phone_number(country_code: str = "+1") -> str:
        """Generate random phone number"""
        area_code = random.randint(200, 999)
        prefix = random.randint(200, 999)
        line_number = random.randint(1000, 9999)
        return f"{country_code}{area_code}{prefix}{line_number}"
    
    @staticmethod
    def generate_credit_card_number(card_type: str = "visa") -> str:
        """Generate valid credit card number for testing"""
        if card_type.lower() == "visa":
            # VISA cards start with 4
            prefix = "4"
            length = 16
        elif card_type.lower() == "mastercard":
            # Mastercard starts with 5
            prefix = "5"
            length = 16
        elif card_type.lower() == "amex":
            # American Express starts with 3
            prefix = "3"
            length = 15
        else:
            prefix = "4"
            length = 16
        
        # Generate random digits
        digits = [int(d) for d in prefix]
        digits.extend([random.randint(0, 9) for _ in range(length - len(digits) - 1)])
        
        # Calculate check digit using Luhn algorithm
        check_digit = TestDataGenerator._calculate_luhn_check_digit(digits)
        digits.append(check_digit)
        
        return ''.join(map(str, digits))
    
    @staticmethod
    def _calculate_luhn_check_digit(digits: List[int]) -> int:
        """Calculate Luhn check digit for credit card validation"""
        total = 0
        for i, digit in enumerate(reversed(digits)):
            if i % 2 == 0:
                doubled = digit * 2
                total += doubled if doubled < 10 else doubled - 9
            else:
                total += digit
        
        return (10 - (total % 10)) % 10
    
    @staticmethod
    def generate_address() -> Dict[str, str]:
        """Generate random address data"""
        street_numbers = [str(random.randint(1, 9999))]
        street_names = ["Main", "Oak", "Elm", "Pine", "Cedar", "Maple", "Washington", "Lincoln"]
        street_types = ["St", "Ave", "Blvd", "Dr", "Ln", "Way", "Circle"]
        cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio"]
        states = ["NY", "CA", "IL", "TX", "AZ", "PA", "FL", "OH", "GA", "NC"]
        
        return {
            "street_number": random.choice(street_numbers),
            "street_name": random.choice(street_names),
            "street_type": random.choice(street_types),
            "city": random.choice(cities),
            "state": random.choice(states),
            "zip_code": str(random.randint(10000, 99999))
        }
    
    @staticmethod
    def generate_user_data() -> Dict[str, Any]:
        """Generate complete user data for testing"""
        first_names = ["John", "Jane", "Michael", "Sarah", "David", "Lisa", "Robert", "Jennifer"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]
        
        return {
            "id": TestDataGenerator.generate_uuid(),
            "first_name": random.choice(first_names),
            "last_name": random.choice(last_names),
            "email": TestDataGenerator.generate_random_email(),
            "phone": TestDataGenerator.generate_phone_number(),
            "address": TestDataGenerator.generate_address(),
            "created_at": TestDataGenerator.generate_timestamp(),
            "is_active": random.choice([True, False])
        }
    
    @staticmethod
    def generate_test_data(data_type: str, pattern: Optional[str] = None, **kwargs) -> Any:
        """Generate various types of test data based on type and pattern
        
        Args:
            data_type: Type of data to generate
            pattern: Optional pattern for data generation
            **kwargs: Additional parameters for specific data types
        """
        if data_type == "uuid":
            return TestDataGenerator.generate_uuid()
        elif data_type == "timestamp":
            return TestDataGenerator.generate_timestamp(kwargs.get("format_type", "iso"))
        elif data_type == "email":
            return TestDataGenerator.generate_random_email(kwargs.get("domain", "test.com"))
        elif data_type == "string":
            return TestDataGenerator.generate_random_string(
                kwargs.get("length", 10),
                kwargs.get("include_special", False)
            )
        elif data_type == "number":
            return TestDataGenerator.generate_random_number(
                kwargs.get("min_val", 1),
                kwargs.get("max_val", 1000)
            )
        elif data_type == "float":
            return TestDataGenerator.generate_random_float(
                kwargs.get("min_val", 0.0),
                kwargs.get("max_val", 1000.0),
                kwargs.get("decimals", 2)
            )
        elif data_type == "phone":
            return TestDataGenerator.generate_phone_number(kwargs.get("country_code", "+1"))
        elif data_type == "credit_card":
            return TestDataGenerator.generate_credit_card_number(kwargs.get("card_type", "visa"))
        elif data_type == "address":
            return TestDataGenerator.generate_address()
        elif data_type == "user":
            return TestDataGenerator.generate_user_data()
        elif data_type == "array":
            length = kwargs.get("length", 5)
            item_type = kwargs.get("item_type", "string")
            return [TestDataGenerator.generate_test_data(item_type, **kwargs) for _ in range(length)]
        else:
            raise ValueError(f"Unknown data type: {data_type}")
    
    @staticmethod
    def generate_dynamic_value(expression: str) -> Any:
        """Generate dynamic values based on expressions like {{uuid}}, {{timestamp}}, etc."""
        if "{{uuid}}" in expression:
            expression = expression.replace("{{uuid}}", TestDataGenerator.generate_uuid())
        if "{{timestamp}}" in expression:
            expression = expression.replace("{{timestamp}}", TestDataGenerator.generate_timestamp())
        if "{{email}}" in expression:
            expression = expression.replace("{{email}}", TestDataGenerator.generate_random_email())
        if "{{random_string}}" in expression:
            expression = expression.replace("{{random_string}}", TestDataGenerator.generate_random_string())
        if "{{random_number}}" in expression:
            expression = expression.replace("{{random_number}}", str(TestDataGenerator.generate_random_number()))
        
        return expression
