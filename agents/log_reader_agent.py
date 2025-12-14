"""Log Reader Agent for parsing and classifying operational logs."""
import json
import re
from typing import Dict, Any, List
from agents.base_agent import BaseAgent

class LogReaderAgent(BaseAgent):
    """Agent for parsing and classifying operational logs."""
    
    def __init__(self):
        super().__init__("LogReaderAgent")
        self.error_patterns = [
            r"error",
            r"exception",
            r"failed",
            r"fatal",
            r"critical",
            r"traceback",
        ]
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse and classify logs.
        
        Args:
            input_data: Dictionary with 'logs' key containing log text
            
        Returns:
            Structured output with classified issues
        """
        self.log_activity("Starting log analysis")
        
        logs = input_data.get("logs", "")
        if not logs:
            return self.create_output("error", {"message": "No logs provided"})
        
        # Parse logs into entries
        log_entries = self._parse_logs(logs)
        self.log_activity(f"Parsed {len(log_entries)} log entries")
        
        # Classify and extract errors
        classified = self._classify_entries(log_entries)
        self.log_activity(f"Found {len(classified['errors'])} errors, {len(classified['warnings'])} warnings")
        
        # Use LLM to analyze critical issues
        if classified['errors']:
            analysis = self._analyze_with_llm(classified['errors'])
        else:
            analysis = {"summary": "No critical errors detected", "issues": []}
        
        return self.create_output("success", {
            "total_entries": len(log_entries),
            "errors": classified['errors'],
            "warnings": classified['warnings'],
            "info": classified['info'],
            "analysis": analysis,
            "critical_count": len(classified['errors'])
        })
    
    def _parse_logs(self, logs: str) -> List[Dict[str, Any]]:
        """Parse log text into structured entries.
        
        Args:
            logs: Raw log text
            
        Returns:
            List of log entry dictionaries
        """
        entries = []
        lines = logs.split('\n')
        
        for i, line in enumerate(lines):
            if not line.strip():
                continue
            
            entry = {
                "line_number": i + 1,
                "content": line.strip(),
                "timestamp": self._extract_timestamp(line),
                "level": self._detect_level(line)
            }
            entries.append(entry)
        
        return entries
    
    def _extract_timestamp(self, line: str) -> str:
        """Extract timestamp from log line.
        
        Args:
            line: Log line text
            
        Returns:
            Extracted timestamp or empty string
        """
        # Common timestamp patterns
        patterns = [
            r'\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}',
            r'\d{4}/\d{2}/\d{2}\s+\d{2}:\d{2}:\d{2}',
            r'\[\d{2}/\w{3}/\d{4}:\d{2}:\d{2}:\d{2}',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, line)
            if match:
                return match.group(0)
        
        return ""
    
    def _detect_level(self, line: str) -> str:
        """Detect log level from line content.
        
        Args:
            line: Log line text
            
        Returns:
            Log level (ERROR, WARNING, INFO)
        """
        line_lower = line.lower()
        
        for pattern in self.error_patterns:
            if re.search(pattern, line_lower):
                return "ERROR"
        
        if re.search(r"warn", line_lower):
            return "WARNING"
        
        return "INFO"
    
    def _classify_entries(self, entries: List[Dict[str, Any]]) -> Dict[str, List]:
        """Classify log entries by severity.
        
        Args:
            entries: List of log entries
            
        Returns:
            Dictionary with classified entries
        """
        classified = {
            "errors": [],
            "warnings": [],
            "info": []
        }
        
        for entry in entries:
            level = entry["level"]
            if level == "ERROR":
                classified["errors"].append(entry)
            elif level == "WARNING":
                classified["warnings"].append(entry)
            else:
                classified["info"].append(entry)
        
        return classified
    
    def _analyze_with_llm(self, errors: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Use LLM to analyze error patterns.
        
        Args:
            errors: List of error entries
            
        Returns:
            Analysis dictionary
        """
        system_prompt = """You are a DevOps log analysis expert. Analyze the provided error logs and:
1. Identify the root cause patterns
2. Categorize errors by type (e.g., network, database, application, config)
3. Determine severity and impact
4. Provide a brief summary

Return your analysis as JSON with this structure:
{
  "summary": "Brief overview of issues",
  "issues": [
    {
      "category": "error category",
      "severity": "high|medium|low",
      "pattern": "what error pattern was detected",
      "affected_components": ["list of affected systems"],
      "line_numbers": [1, 2, 3]
    }
  ]
}"""
        
        # Prepare error content (limit to first 10 errors to save tokens)
        error_content = "\n".join([
            f"Line {e['line_number']}: {e['content']}" 
            for e in errors[:10]
        ])
        
        user_message = f"Analyze these error logs:\n\n{error_content}"
        
        try:
            response = self.call_llm(system_prompt, user_message)
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            else:
                return {"summary": response, "issues": []}
        except Exception as e:
            self.log_activity(f"LLM analysis failed: {str(e)}", "warning")
            return {
                "summary": "Analysis failed, showing raw errors",
                "issues": [{"category": "unknown", "severity": "high", "pattern": "error detected"}]
            }
