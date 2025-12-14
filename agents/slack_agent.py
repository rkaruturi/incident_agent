"""Slack Agent for sending notifications via webhook."""
import requests
from typing import Dict, Any
from agents.base_agent import BaseAgent
from config import Config

class SlackAgent(BaseAgent):
    """Agent for sending notifications to Slack."""
    
    def __init__(self):
        super().__init__("SlackAgent")
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send notification to Slack.
        
        Args:
            input_data: Dictionary with notification details
            
        Returns:
            Structured output with send status
        """
        if not Config.SLACK_ENABLED:
            self.log_activity("Slack not configured, skipping notification")
            return self.create_output("skipped", {
                "message": "Slack webhook not configured"
            })
        
        self.log_activity("Sending Slack notification")
        
        # Extract data
        summary = input_data.get("summary", "DevOps incident detected")
        critical_count = input_data.get("critical_count", 0)
        issues = input_data.get("issues", [])
        workflow_id = input_data.get("workflow_id", "unknown")
        
        # Format message
        message = self._format_slack_message(summary, critical_count, issues, workflow_id)
        
        # Send to Slack
        try:
            response = requests.post(
                Config.SLACK_WEBHOOK_URL,
                json=message,
                timeout=10
            )
            response.raise_for_status()
            
            self.log_activity("Slack notification sent successfully")
            return self.create_output("success", {
                "message": "Notification sent to Slack",
                "channel": "configured_webhook"
            })
            
        except requests.exceptions.RequestException as e:
            self.log_activity(f"Slack notification failed: {str(e)}", "error")
            return self.create_output("error", {
                "message": f"Failed to send Slack notification: {str(e)}"
            })
    
    def _format_slack_message(self, summary: str, critical_count: int, 
                             issues: list, workflow_id: str) -> Dict[str, Any]:
        """Format message for Slack.
        
        Args:
            summary: Analysis summary
            critical_count: Number of critical issues
            issues: List of detected issues
            workflow_id: Workflow identifier
            
        Returns:
            Slack message payload
        """
        # Determine severity color
        if critical_count >= 5:
            color = "danger"  # Red
            emoji = "🚨"
        elif critical_count >= 2:
            color = "warning"  # Yellow
            emoji = "⚠️"
        else:
            color = "good"  # Green
            emoji = "ℹ️"
        
        # Build issue list
        issue_text = ""
        for idx, issue in enumerate(issues[:5], 1):  # Show first 5
            category = issue.get("category", "Unknown")
            severity = issue.get("severity", "unknown").upper()
            pattern = issue.get("pattern", "No description")[:100]
            issue_text += f"{idx}. *{category}* ({severity}): {pattern}\n"
        
        if len(issues) > 5:
            issue_text += f"_... and {len(issues) - 5} more issues_\n"
        
        # Create Slack message
        message = {
            "text": f"{emoji} DevOps Incident Alert - {critical_count} Critical Issue(s)",
            "attachments": [
                {
                    "color": color,
                    "title": f"Incident Analysis Report - {workflow_id}",
                    "fields": [
                        {
                            "title": "Summary",
                            "value": summary,
                            "short": False
                        },
                        {
                            "title": "Critical Issues",
                            "value": str(critical_count),
                            "short": True
                        },
                        {
                            "title": "Total Issues",
                            "value": str(len(issues)),
                            "short": True
                        }
                    ],
                    "text": f"*Detected Issues:*\n{issue_text}" if issue_text else "No specific issues detailed",
                    "footer": "Multi-Agent DevOps Analysis System",
                    "ts": int(datetime.now().timestamp())
                }
            ]
        }
        
        return message

# Import for timestamp
from datetime import datetime
