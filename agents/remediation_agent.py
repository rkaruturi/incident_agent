"""Enhanced Remediation Agent with Vector KB support."""
import json
import re
from typing import Dict, Any, List
from agents.base_agent import BaseAgent

# Try to import vector KB, fall back to simple KB if not available
try:
    from vector_kb import VectorKnowledgeBase
    VECTOR_KB_AVAILABLE = True
except ImportError:
    VECTOR_KB_AVAILABLE = False
    print("⚠️ Vector KB not available, using simple keyword matching")

from knowledge_base import search_knowledge_base, KNOWLEDGE_BASE

class RemediationAgent(BaseAgent):
    """Agent for mapping detected issues to remediation solutions with vector KB support."""
    
    def __init__(self, use_vector_kb: bool = True):
        """Initialize remediation agent.
        
        Args:
            use_vector_kb: Whether to use vector KB (requires dependencies)
        """
        super().__init__("RemediationAgent")
        
        # Initialize vector KB if available and requested
        self.use_vector_kb = use_vector_kb and VECTOR_KB_AVAILABLE
        
        if self.use_vector_kb:
            try:
                self.vector_kb = VectorKnowledgeBase()
                self.log_activity("Vector KB initialized successfully")
            except Exception as e:
                self.log_activity(f"Vector KB init failed: {e}, falling back to simple KB", "warning")
                self.use_vector_kb = False
                self.vector_kb = None
        else:
            self.vector_kb = None
            self.log_activity("Using simple keyword-based KB")
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate remediation recommendations for detected issues.
        
        Args:
            input_data: Dictionary with 'issues' key containing detected issues
            
        Returns:
            Structured output with remediation recommendations
        """
        self.log_activity("Starting remediation analysis")
        
        issues = input_data.get("issues", [])
        if not issues:
            return self.create_output("success", {
                "message": "No issues to remediate",
                "recommendations": []
            })
        
        recommendations = []
        
        for issue in issues:
            self.log_activity(f"Analyzing issue: {issue.get('category', 'unknown')}")
            
            # Search knowledge base (vector or simple)
            kb_result = self._search_kb(issue)
            
            # Use LLM to enhance with context-specific recommendations
            llm_recommendation = self._get_llm_recommendation(issue, kb_result)
            
            recommendation = {
                "issue_category": issue.get("category", "unknown"),
                "severity": issue.get("severity", "medium"),
                "pattern": issue.get("pattern", ""),
                "kb_search_method": "vector_semantic" if self.use_vector_kb else "keyword_matching",
                "knowledge_base_match": kb_result is not None,
                "similarity_score": kb_result.get("similarity_score") if self.use_vector_kb and kb_result else None,
                "root_causes": kb_result.get("root_causes", []) if kb_result else [],
                "remediation_steps": kb_result.get("remediation_steps", []) if kb_result else [],
                "prevention": kb_result.get("prevention", []) if kb_result else [],
                "impact": kb_result.get("impact", "Unknown") if kb_result else "Unknown",
                "ai_analysis": llm_recommendation,
                "priority": self._calculate_priority(issue)
            }
            
            recommendations.append(recommendation)
        
        self.log_activity(f"Generated {len(recommendations)} remediation recommendations")
        
        return self.create_output("success", {
            "total_issues": len(issues),
            "recommendations": recommendations,
            "high_priority_count": sum(1 for r in recommendations if r["priority"] == "high"),
            "kb_matches": sum(1 for r in recommendations if r["knowledge_base_match"]),
            "search_method": "vector_semantic" if self.use_vector_kb else "keyword_matching"
        })
    
    def _search_kb(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """Search knowledge base for matching issue.
        
        Args:
            issue: Issue dictionary
            
        Returns:
            Knowledge base entry or None
        """
        if self.use_vector_kb:
            return self._search_vector_kb(issue)
        else:
            return self._search_simple_kb(issue)
    
    def _search_vector_kb(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """Search using vector semantic search.
        
        Args:
            issue: Issue dictionary
            
        Returns:
            Best matching KB entry or None
        """
        category = issue.get("category", "")
        pattern = issue.get("pattern", "")
        
        # Create search query from issue
        query = f"{category} {pattern}"
        
        try:
            # Search with category filter if available
            filter_metadata = {'category': category} if category else None
            results = self.vector_kb.search(query, k=1, filter_metadata=filter_metadata)
            
            if results and len(results) > 0:
                best_match = results[0]
                
                # Only return if similarity is good enough (lower score = better in ChromaDB)
                if best_match['similarity_score'] < 1.5:  # Threshold tuning
                    self.log_activity(
                        f"Vector KB match: {best_match['metadata'].get('issue_type', 'unknown')} "
                        f"(score: {best_match['similarity_score']:.3f})"
                    )
                    
                    # Extract structured data from metadata
                    metadata = best_match['metadata']
                    return {
                        'issue_type': metadata.get('issue_type', 'unknown'),
                        'root_causes': metadata.get('root_causes', []),
                        'remediation_steps': metadata.get('remediation_steps', []),
                        'prevention': metadata.get('prevention', []),
                        'impact': metadata.get('impact', 'Unknown'),
                        'severity': metadata.get('severity', 'unknown'),
                        'similarity_score': best_match['similarity_score']
                    }
            
            self.log_activity("No good vector KB match found")
            return None
            
        except Exception as e:
            self.log_activity(f"Vector search failed: {e}, falling back to simple search", "warning")
            return self._search_simple_kb(issue)
    
    def _search_simple_kb(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """Search using simple keyword matching (fallback).
        
        Args:
            issue: Issue dictionary
            
        Returns:
            Knowledge base entry or None
        """
        category = issue.get("category", "")
        pattern = issue.get("pattern", "")
        
        # Extract keywords from pattern
        keywords = re.findall(r'\w+', pattern.lower())
        
        # Search knowledge base
        result = search_knowledge_base(category, keywords)
        
        if result:
            self.log_activity(f"Simple KB match for {category}: {result.get('issue_type')}")
        else:
            self.log_activity(f"No KB match found for {category}")
        
        return result
    
    def _get_llm_recommendation(self, issue: Dict[str, Any], kb_result: Dict[str, Any]) -> str:
        """Get AI-enhanced recommendation.
        
        Args:
            issue: Issue dictionary
            kb_result: Knowledge base result (may be None)
            
        Returns:
            AI-generated recommendation text
        """
        system_prompt = """You are a DevOps remediation expert. 
Given an issue and optionally some knowledge base information, provide:
1. Immediate actions to take
2. Root cause analysis
3. Long-term fix recommendations

Be specific, actionable, and prioritize business continuity."""

        # Prepare context
        context = f"""
Issue Category: {issue.get('category', 'unknown')}
Severity: {issue.get('severity', 'unknown')}
Pattern: {issue.get('pattern', 'No pattern provided')}
Affected Components: {', '.join(issue.get('affected_components', ['Unknown']))}
"""
        
        if kb_result:
            search_method = "Vector Semantic Search" if self.use_vector_kb else "Keyword Matching"
            context += f"""

Knowledge Base Match ({search_method}):
Root Causes: {', '.join(kb_result.get('root_causes', [])[:3])}
Known Remediation: {', '.join(kb_result.get('remediation_steps', [])[:3])}
"""
        
        user_message = f"{context}\n\nProvide immediate remediation steps (max 200 words):"
        
        try:
            response = self.call_llm(system_prompt, user_message)
            return response
        except Exception as e:
            self.log_activity(f"LLM recommendation failed: {str(e)}", "warning")
            return "AI analysis unavailable. Follow knowledge base recommendations or consult documentation."
    
    def _calculate_priority(self, issue: Dict[str, Any]) -> str:
        """Calculate priority based on severity and impact.
        
        Args:
            issue: Issue dictionary
            
        Returns:
            Priority level (critical, high, medium, low)
        """
        severity = issue.get("severity", "medium").lower()
        
        if severity == "critical":
            return "critical"
        elif severity == "high":
            return "high"
        elif severity == "medium":
            return "medium"
        else:
            return "low"
