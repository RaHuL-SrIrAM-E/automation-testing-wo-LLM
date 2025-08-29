"""
Custom exceptions for the API Test Generator
"""


class TemplateGenerationError(Exception):
    """Custom exception for template generation issues"""
    pass


class DependencyResolutionError(Exception):
    """Custom exception for dependency resolution issues"""
    pass


class ValidationError(Exception):
    """Custom exception for input validation issues"""
    pass


class InputParsingError(Exception):
    """Custom exception for input parsing issues"""
    pass


class TestExecutionError(Exception):
    """Custom exception for test execution issues"""
    pass


class ConfigurationError(Exception):
    """Custom exception for configuration issues"""
    pass
