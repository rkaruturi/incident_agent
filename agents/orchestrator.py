"""Orchestrator agent for managing the multi-agent workflow."""
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from agents.log_reader_agent import LogReaderAgent
from agents.remediation_agent import RemediationAgent
from agents.cookbook_agent import CookbookAgent
from agents.slack_agent import SlackAgent
from agents.jira_agent import JIRAAgent

class OrchestratorAgent(BaseAgent):
    """Orchestrator for coordinating agent workflow."""
    
    def __init__(self):
        super().__init__("OrchestratorAgent")
        self.workflow_state = {}
        
        # Initialize all agents
        self.log_activity("Initializing all agents")
        self.log_reader = LogReaderAgent()
        self.remediation_agent = RemediationAgent()
        self.cookbook_agent = CookbookAgent()
        self.slack_agent = SlackAgent()
        self.jira_agent = JIRAAgent()
        self.log_activity("All agents initialized successfully")
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the full incident analysis workflow.
        
        Args:
            input_data: Dictionary with 'logs' key
            
        Returns:
            Aggregated results from all agents
        """
        self.log_activity("Starting incident analysis workflow")
        
        results = {
            "workflow_id": self._generate_workflow_id(),
            "agents_executed": [],
            "outputs": {},
            "status": "in_progress"
        }
        
        try:
            # Step 1: Log Analysis
            self.log_activity("Step 1: Analyzing logs")
            log_result = self.log_reader.process(input_data)
            results["outputs"]["log_analysis"] = log_result
            results["agents_executed"].append("LogReaderAgent")
            
            if log_result["status"] != "success":
                results["status"] = "failed"
                results["error"] = "Log analysis failed"
                return self.create_output("error", results)
            
            # Check if we found critical issues
            critical_count = log_result["data"].get("critical_count", 0)
            self.log_activity(f"Found {critical_count} critical issues")
            
            # Step 2: Remediation (always run if there are any issues)
            if critical_count > 0:
                self.log_activity("Step 2: Generating remediation")
                remediation_result = self.remediation_agent.process({
                    "issues": log_result["data"]["analysis"]["issues"]
                })
                results["outputs"]["remediation"] = remediation_result
                results["agents_executed"].append("RemediationAgent")
            else:
                self.log_activity("No critical issues, skipping remediation")
                remediation_result = None
            
            # Step 3: Cookbook (always run if there are any issues)
            if critical_count > 0 and remediation_result:
                self.log_activity("Step 3: Generating runbook")
                cookbook_result = self.cookbook_agent.process({
                    "issues": log_result["data"]["analysis"]["issues"],
                    "remediation": remediation_result
                })
                results["outputs"]["cookbook"] = cookbook_result
                results["agents_executed"].append("CookbookAgent")
                
                # Store runbook for export
                results["runbook_markdown"] = cookbook_result["data"].get("runbook_markdown", "")
            
            # Step 4: Notifications (if critical issues exist)
            if critical_count > 0:
                # Slack notification
                self.log_activity("Step 4a: Sending Slack notification")
                slack_result = self.slack_agent.process({
                    "summary": log_result["data"]["analysis"]["summary"],
                    "critical_count": critical_count,
                    "issues": log_result["data"]["analysis"]["issues"],
                    "workflow_id": results["workflow_id"]
                })
                results["outputs"]["slack"] = slack_result
                if slack_result["status"] != "skipped":
                    results["agents_executed"].append("SlackAgent")
                
                # JIRA ticket creation
                self.log_activity("Step 4b: Creating JIRA ticket")
                jira_result = self.jira_agent.process({
                    "issues": log_result["data"]["analysis"]["issues"],
                    "summary": log_result["data"]["analysis"]["summary"],
                    "workflow_id": results["workflow_id"]
                })
                results["outputs"]["jira"] = jira_result
                if jira_result["status"] != "skipped":
                    results["agents_executed"].append("JIRAAgent")
            
            results["status"] = "completed"
            self.log_activity("Workflow completed successfully")
            
            return self.create_output("success", results)
            
        except Exception as e:
            self.log_activity(f"Workflow failed: {str(e)}", "error")
            results["status"] = "failed"
            results["error"] = str(e)
            return self.create_output("error", results)
    
    def _generate_workflow_id(self) -> str:
        """Generate unique workflow ID."""
        from datetime import datetime
        return f"workflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def add_agent(self, agent_type: str, agent: BaseAgent):
        """Add a specialized agent to the workflow.
        
        Args:
            agent_type: Type of agent (remediation, cookbook, slack, jira)
            agent: Agent instance
        """
        if agent_type == "remediation":
            self.remediation_agent = agent
        elif agent_type == "cookbook":
            self.cookbook_agent = agent
        elif agent_type == "slack":
            self.slack_agent = agent
        elif agent_type == "jira":
            self.jira_agent = agent
        
        self.log_activity(f"Added {agent_type} agent to workflow")
    
    def get_workflow_summary(self, results: Dict[str, Any]) -> str:
        """Generate human-readable workflow summary.
        
        Args:
            results: Workflow results
            
        Returns:
            Formatted summary string
        """
        if results["status"] != "success":
            return "Workflow failed"
        
        data = results["data"]
        summary_lines = [
            f"Workflow ID: {data['workflow_id']}",
            f"Status: {data['status']}",
            f"Agents Executed: {', '.join(data['agents_executed'])}",
            ""
        ]
        
        # Add log analysis summary
        if "log_analysis" in data["outputs"]:
            log_data = data["outputs"]["log_analysis"]["data"]
            summary_lines.extend([
                "Log Analysis:",
                f"  - Total entries: {log_data['total_entries']}",
                f"  - Errors: {log_data['critical_count']}",
                f"  - Summary: {log_data['analysis']['summary']}",
                ""
            ])
        
        return "\n".join(summary_lines)
