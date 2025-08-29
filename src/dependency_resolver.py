"""
Dependency resolver for handling variable dependencies between API calls
"""

import networkx as nx
from typing import Dict, List, Set, Tuple, Any, Optional
from src.exceptions import DependencyResolutionError


class DependencyResolver:
    """Resolves dependencies between API calls and determines execution order"""
    
    def __init__(self):
        self.dependency_graph = nx.DiGraph()
        self.variable_mappings = {}
        self.execution_order = []
    
    def build_dependency_graph(self, sequence: List[Dict[str, Any]]) -> nx.DiGraph:
        """Build directed graph of API call dependencies
        
        Args:
            sequence: List of API sequence steps
            
        Returns:
            NetworkX directed graph representing dependencies
        """
        self.dependency_graph.clear()
        
        # Add nodes for each step
        for step in sequence:
            step_id = step.get("step")
            self.dependency_graph.add_node(step_id, step=step)
        
        # Analyze dependencies between steps
        for i, step in enumerate(sequence):
            step_id = step.get("step")
            current_step = step
            
            # Check if this step depends on previous steps
            dependencies = self._find_step_dependencies(current_step, sequence[:i])
            
            for dep_step_id in dependencies:
                self.dependency_graph.add_edge(dep_step_id, step_id)
        
        return self.dependency_graph
    
    def _find_step_dependencies(self, current_step: Dict[str, Any], previous_steps: List[Dict[str, Any]]) -> Set[int]:
        """Find dependencies of current step on previous steps
        
        Args:
            current_step: Current step being analyzed
            previous_steps: List of previous steps
            
        Returns:
            Set of step IDs that current step depends on
        """
        dependencies = set()
        
        # Check for variable references in current step
        current_vars = self._extract_variable_references(current_step)
        
        for prev_step in previous_steps:
            prev_step_id = prev_step.get("step")
            prev_vars = self._extract_output_variables(prev_step)
            
            # If current step uses variables from previous step, add dependency
            if current_vars.intersection(prev_vars):
                dependencies.add(prev_step_id)
        
        return dependencies
    
    def _extract_variable_references(self, step: Dict[str, Any]) -> Set[str]:
        """Extract variable references from a step
        
        Args:
            step: Step to analyze
            
        Returns:
            Set of variable names referenced in the step
        """
        variables = set()
        
        # Check API call parameters
        api_call = step.get("api_call", {})
        
        # Check headers
        headers = api_call.get("headers", {})
        for value in headers.values():
            if isinstance(value, str) and value.startswith("{{") and value.endswith("}}"):
                var_name = value[2:-2].strip()
                variables.add(var_name)
        
        # Check query parameters
        query_params = api_call.get("query_params", {})
        for value in query_params.values():
            if isinstance(value, str) and value.startswith("{{") and value.endswith("}}"):
                var_name = value[2:-2].strip()
                variables.add(var_name)
        
        # Check request body
        body = api_call.get("body", {})
        if isinstance(body, dict):
            variables.update(self._extract_vars_from_dict(body))
        elif isinstance(body, str) and body.startswith("{{") and body.endswith("}}"):
            var_name = body[2:-2].strip()
            variables.add(var_name)
        
        # Check validations
        validations = step.get("validations", {})
        response_body = validations.get("response_body", {})
        field_validations = response_body.get("field_validations", {})
        for value in field_validations.values():
            if isinstance(value, str) and value.startswith("{{") and value.endswith("}}"):
                var_name = value[2:-2].strip()
                variables.add(var_name)
        
        return variables
    
    def _extract_vars_from_dict(self, data: Dict[str, Any]) -> Set[str]:
        """Recursively extract variable references from dictionary
        
        Args:
            data: Dictionary to analyze
            
        Returns:
            Set of variable names found
        """
        variables = set()
        
        for key, value in data.items():
            if isinstance(value, str) and value.startswith("{{") and value.endswith("}}"):
                var_name = value[2:-2].strip()
                variables.add(var_name)
            elif isinstance(value, dict):
                variables.update(self._extract_vars_from_dict(value))
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        variables.update(self._extract_vars_from_dict(item))
                    elif isinstance(item, str) and item.startswith("{{") and item.endswith("}}"):
                        var_name = item[2:-2].strip()
                        variables.add(var_name)
        
        return variables
    
    def _extract_output_variables(self, step: Dict[str, Any]) -> Set[str]:
        """Extract variables that a step outputs
        
        Args:
            step: Step to analyze
            
        Returns:
            Set of variable names that the step outputs
        """
        variables = set()
        
        # Check data extraction
        extractions = step.get("data_extraction", {})
        for var_name in extractions.keys():
            variables.add(var_name)
        
        # Check if step generates any other variables
        # This could be extended based on specific requirements
        
        return variables
    
    def resolve_execution_order(self, graph: Optional[nx.DiGraph] = None) -> List[int]:
        """Resolve execution order using topological sort
        
        Args:
            graph: Optional dependency graph, uses self.dependency_graph if None
            
        Returns:
            List of step IDs in execution order
        """
        if graph is None:
            graph = self.dependency_graph
        
        try:
            # Perform topological sort
            execution_order = list(nx.topological_sort(graph))
            self.execution_order = execution_order
            return execution_order
        except nx.NetworkXError as e:
            if "circular" in str(e).lower():
                raise DependencyResolutionError("Circular dependency detected in API sequence")
            else:
                raise DependencyResolutionError(f"Failed to resolve execution order: {e}")
    
    def extract_variable_mappings(self, sequence: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """Extract variable mappings between API calls
        
        Args:
            sequence: List of API sequence steps
            
        Returns:
            Dictionary mapping variable names to their source step and path
        """
        mappings = {}
        
        for step in sequence:
            step_id = step.get("step")
            extractions = step.get("data_extraction", {})
            
            for var_name, json_path in extractions.items():
                mappings[var_name] = {
                    "source_step": step_id,
                    "json_path": json_path,
                    "step_name": step.get("name", f"Step {step_id}")
                }
        
        self.variable_mappings = mappings
        return mappings
    
    def validate_dependencies(self, graph: Optional[nx.DiGraph] = None) -> bool:
        """Check for circular dependencies and other issues
        
        Args:
            graph: Optional dependency graph, uses self.dependency_graph if None
            
        Returns:
            True if dependencies are valid, False otherwise
        """
        if graph is None:
            graph = self.dependency_graph
        
        # Check for circular dependencies
        try:
            cycles = list(nx.simple_cycles(graph))
            if cycles:
                raise DependencyResolutionError(f"Circular dependencies detected: {cycles}")
        except nx.NetworkXNoCycle:
            pass  # No cycles found
        
        # Check for disconnected components
        if not nx.is_weakly_connected(graph):
            # This might be acceptable depending on requirements
            pass
        
        return True
    
    def get_step_dependencies(self, step_id: int) -> List[int]:
        """Get direct dependencies of a specific step
        
        Args:
            step_id: ID of the step
            
        Returns:
            List of step IDs that the specified step depends on
        """
        if step_id not in self.dependency_graph:
            return []
        
        return list(self.dependency_graph.predecessors(step_id))
    
    def get_step_dependents(self, step_id: int) -> List[int]:
        """Get steps that depend on a specific step
        
        Args:
            step_id: ID of the step
            
        Returns:
            List of step IDs that depend on the specified step
        """
        if step_id not in self.dependency_graph:
            return []
        
        return list(self.dependency_graph.successors(step_id))
    
    def get_execution_path(self, target_step: int) -> List[int]:
        """Get the execution path to reach a specific step
        
        Args:
            target_step: ID of the target step
            
        Returns:
            List of step IDs in the path to reach the target step
        """
        if target_step not in self.dependency_graph:
            return []
        
        # Find all ancestors (steps that must be executed before)
        ancestors = set(nx.ancestors(self.dependency_graph, target_step))
        ancestors.add(target_step)
        
        # Return in dependency order
        return [step for step in self.execution_order if step in ancestors]
    
    def analyze_dependency_complexity(self) -> Dict[str, Any]:
        """Analyze the complexity of the dependency graph
        
        Returns:
            Dictionary with complexity metrics
        """
        if not self.dependency_graph.nodes():
            return {}
        
        return {
            "total_steps": len(self.dependency_graph.nodes()),
            "total_dependencies": len(self.dependency_graph.edges()),
            "max_dependencies_per_step": max(
                len(list(self.dependency_graph.predecessors(node))) 
                for node in self.dependency_graph.nodes()
            ),
            "min_dependencies_per_step": min(
                len(list(self.dependency_graph.predecessors(node))) 
                for node in self.dependency_graph.nodes()
            ),
            "avg_dependencies_per_step": len(self.dependency_graph.edges()) / len(self.dependency_graph.nodes()),
            "has_circular_dependencies": not nx.is_directed_acyclic_graph(self.dependency_graph),
            "is_connected": nx.is_weakly_connected(self.dependency_graph)
        }
    
    def optimize_execution_order(self) -> List[int]:
        """Optimize execution order for better performance
        
        Returns:
            Optimized list of step IDs in execution order
        """
        if not self.dependency_graph.nodes():
            return []
        
        # Use topological sort with priority based on dependency depth
        def get_priority(node):
            # Higher priority for nodes with fewer dependencies
            return len(list(self.dependency_graph.predecessors(node)))
        
        # Sort nodes by priority (fewer dependencies first)
        sorted_nodes = sorted(
            self.dependency_graph.nodes(),
            key=get_priority
        )
        
        # Apply topological sort with priority
        execution_order = []
        visited = set()
        
        def visit(node):
            if node in visited:
                return
            if node in execution_order:
                return
            
            # Visit dependencies first
            for dep in sorted(self.dependency_graph.predecessors(node), key=get_priority):
                visit(dep)
            
            execution_order.append(node)
            visited.add(node)
        
        for node in sorted_nodes:
            visit(node)
        
        self.execution_order = execution_order
        return execution_order
