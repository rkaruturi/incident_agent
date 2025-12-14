"""Streamlit UI for DevOps Incident Analysis System."""
import streamlit as st
import json
from datetime import datetime
from agents.orchestrator import OrchestratorAgent
from config import Config

# Page configuration
st.set_page_config(
    page_title="DevOps Incident Analyzer",
    page_icon="🔧",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .status-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success { background-color: #d4edda; border-left: 5px solid #28a745; }
    .error { background-color: #f8d7da; border-left: 5px solid #dc3545; }
    .warning { background-color: #fff3cd; border-left: 5px solid #ffc107; }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function."""
    
    # Initialize session state
    if 'initialized' not in st.session_state:
        st.session_state.initialized = True
        st.session_state.analysis_result = None
    
    # Header
    st.markdown('<div class="main-header">🔧 DevOps Incident Analysis System</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Check API key
        try:
            Config.validate()
            st.success("✅ OpenRouter API configured")
        except ValueError as e:
            st.error(f"❌ {str(e)}")
            st.info("Please create a .env file with your OPENROUTER_API_KEY")
            return
        
        st.write(f"**Model:** {Config.OPENROUTER_MODEL}")
        
        # Integration status
        st.subheader("Integrations")
        if Config.SLACK_ENABLED:
            st.success("✅ Slack enabled")
        else:
            st.info("ℹ️ Slack not configured")
        
        if Config.JIRA_ENABLED:
            st.success("✅ JIRA enabled")
        else:
            st.info("ℹ️ JIRA not configured")
        
        st.divider()
        
        # Agent status
        st.subheader("Active Agents")
        st.write("✅ Orchestrator")
        st.write("✅ Log Reader")
        st.write("✅ Remediation + KB")
        st.write("✅ Cookbook")
        st.write("✅ Slack")
        st.write("✅ JIRA")
        
        st.divider()
        
        # KB Upload Section
        st.subheader("📚 Upload Knowledge Base")
        
        # Try to import vector KB
        try:
            from vector_kb import upload_kb_document
            vector_kb_available = True
        except ImportError:
            vector_kb_available = False
        
        if vector_kb_available:
            st.success("🚀 Vector KB Ready")
            
            # File uploader for KB documents
            kb_file = st.file_uploader(
                "Upload KB Document",
                type=["pdf", "json", "txt", "md"],
                help="Upload PDF runbooks, JSON KB, or text files",
                key="kb_file_uploader"
            )
            
            if kb_file:
                # Category and severity inputs
                col1, col2 = st.columns(2)
                with col1:
                    category = st.selectbox(
                        "Category",
                        ["database", "application", "network", "kubernetes", "config", "custom"],
                        key="kb_category"
                    )
                with col2:
                    severity = st.selectbox(
                        "Severity",
                        ["critical", "high", "medium", "low"],
                        key="kb_severity"
                    )
                
                if st.button("📥 Add to Knowledge Base"):
                    with st.spinner("Processing document..."):
                        try:
                            # Save uploaded file temporarily
                            import tempfile
                            import os
                            
                            suffix = os.path.splitext(kb_file.name)[1]
                            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                                tmp_file.write(kb_file.getvalue())
                                tmp_path = tmp_file.name
                            
                            # Upload to KB
                            chunks = upload_kb_document(
                                tmp_path,
                                category=category,
                                severity=severity
                            )
                            
                            # Clean up temp file
                            os.unlink(tmp_path)
                            
                            st.success(f"✅ Added {chunks} chunks to KB!")
                            st.info("Reload app to use updated KB")
                            
                        except Exception as e:
                            st.error(f"❌ Upload failed: {str(e)}")
        else:
            st.info("📦 Vector KB not installed")
            st.write("To enable KB upload:")
            st.code("pip install chromadb langchain langchain-community sentence-transformers pypdf", language="bash")
            st.write("Then restart the app")
    
    # Main content
    st.header("📤 Upload Operational Logs")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose a log file",
        type=["txt", "log", "json"],
        help="Upload operational logs for analysis",
        key="log_file_uploader"
    )
    
    # Text area for direct input
    st.subheader("Or paste logs directly:")
    log_text = st.text_area(
        "Log content",
        height=200,
        placeholder="Paste your operational logs here...",
        key="log_text_area"
    )
    
    # Process button
    if st.button("🚀 Analyze Logs", type="primary", key="analyze_button"):
        # Get log content
        logs = ""
        if uploaded_file:
            logs = uploaded_file.read().decode("utf-8")
        elif log_text:
            logs = log_text
        else:
            st.warning("⚠️ Please upload a file or paste log content")
            return
        
        # Process logs
        with st.spinner("🔍 Analyzing logs..."):
            try:
                # Initialize orchestrator
                orchestrator = OrchestratorAgent()
                
                # Run analysis
                result = orchestrator.process({"logs": logs})
                
                if result["status"] == "success":
                    st.success("✅ Analysis completed successfully!")
                    
                    data = result["data"]
                    
                    # Display workflow summary
                    st.subheader("📊 Workflow Summary")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Workflow ID", data["workflow_id"])
                    with col2:
                        st.metric("Status", data["status"].upper())
                    with col3:
                        st.metric("Agents Used", len(data["agents_executed"]))
                    
                    # Log Analysis Results
                    if "log_analysis" in data["outputs"]:
                        st.subheader("📋 Log Analysis")
                        log_data = data["outputs"]["log_analysis"]["data"]
                        
                        # Metrics
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Total Entries", log_data["total_entries"])
                        with col2:
                            st.metric("Errors", log_data["critical_count"], 
                                     delta=None if log_data["critical_count"] == 0 else "Critical")
                        with col3:
                            st.metric("Warnings", len(log_data["warnings"]))
                        with col4:
                            st.metric("Info", len(log_data["info"]))
                        
                        # Analysis summary
                        st.markdown("### 🔍 Analysis Summary")
                        st.info(log_data["analysis"]["summary"])
                        
                        # Detected issues
                        if log_data["analysis"].get("issues"):
                            st.markdown("### ⚠️ Detected Issues")
                            for idx, issue in enumerate(log_data["analysis"]["issues"], 1):
                                with st.expander(f"Issue {idx}: {issue.get('category', 'Unknown')} ({issue.get('severity', 'unknown').upper()})"):
                                    st.write(f"**Pattern:** {issue.get('pattern', 'N/A')}")
                                    st.write(f"**Affected Components:** {', '.join(issue.get('affected_components', ['Unknown']))}")
                                    st.write(f"**Line Numbers:** {', '.join(map(str, issue.get('line_numbers', [])))}")
                        
                        # Error details
                        if log_data["errors"]:
                            with st.expander(f"📛 View Error Details ({len(log_data['errors'])} errors)"):
                                for error in log_data["errors"][:20]:  # Show first 20
                                    st.code(f"Line {error['line_number']}: {error['content']}")
                    
                    # Remediation Results
                    if "remediation" in data["outputs"]:
                        st.subheader("💊 Remediation Recommendations")
                        remed_data = data["outputs"]["remediation"]["data"]
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Recommendations", remed_data.get("total_issues", 0))
                        with col2:
                            st.metric("KB Matches", remed_data.get("kb_matches", 0))
                        
                        for idx, rec in enumerate(remed_data.get("recommendations", []), 1):
                            priority_color = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}
                            priority_emoji = priority_color.get(rec.get("priority", "medium"), "⚪")
                            
                            with st.expander(f"{priority_emoji} {rec.get('issue_category', 'Issue').title()} - {rec.get('severity', 'unknown').upper()}"):
                                if rec.get("knowledge_base_match"):
                                    st.success("✅ Matched in Knowledge Base")
                                
                                st.write(f"**Impact:** {rec.get('impact', 'Unknown')}")
                                
                                if rec.get("root_causes"):
                                    st.write("**Root Causes:**")
                                    for cause in rec["root_causes"][:3]:
                                        st.write(f"- {cause}")
                                
                                if rec.get("remediation_steps"):
                                    st.write("**Remediation Steps:**")
                                    for i, step in enumerate(rec["remediation_steps"][:5], 1):
                                        st.write(f"{i}. {step}")
                                
                                if rec.get("ai_analysis"):
                                    st.info(rec["ai_analysis"])
                    
                    # Runbook
                    if "cookbook" in data["outputs"]:
                        st.subheader("📖 Generated Runbook")
                        cookbook_data = data["outputs"]["cookbook"]["data"]
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Total Steps", cookbook_data.get("total_steps", 0))
                        with col2:
                            st.metric("Est. Time", cookbook_data.get("estimated_time", "Unknown"))
                        
                        runbook_md = cookbook_data.get("runbook_markdown", "")
                        if runbook_md:
                            with st.expander("📄 View Runbook", expanded=True):
                                st.markdown(runbook_md)
                            
                            # Download runbook
                            st.download_button(
                                label="📥 Download Runbook (Markdown)",
                                data=runbook_md,
                                file_name=f"runbook_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                                mime="text/markdown"
                            )
                    
                    # Slack Status
                    if "slack" in data["outputs"]:
                        slack_data = data["outputs"]["slack"]
                        if slack_data["status"] == "success":
                            st.success(f"✅ Slack notification sent: {slack_data['data'].get('message', '')}")
                        elif slack_data["status"] == "skipped":
                            st.info(f"ℹ️ Slack skipped: {slack_data['data'].get('message', '')}")
                        else:
                            st.warning(f"⚠️ Slack failed: {slack_data['data'].get('message', '')}")
                    
                    # JIRA Status
                    if "jira" in data["outputs"]:
                        jira_data = data["outputs"]["jira"]
                        if jira_data["status"] == "success":
                            ticket_url = jira_data["data"].get("ticket_url", "")
                            ticket_key = jira_data["data"].get("ticket_key", "")
                            st.success(f"✅ JIRA ticket created: [{ticket_key}]({ticket_url})")
                        elif jira_data["status"] == "skipped":
                            st.info(f"ℹ️ JIRA skipped: {jira_data['data'].get('message', '')}")
                        else:
                            st.warning(f"⚠️ JIRA failed: {jira_data['data'].get('message', '')}")
                    
                    # Full JSON output
                    with st.expander("🔧 View Full JSON Output"):
                        st.json(result, expanded=False)
                    
                    # Export button
                    st.download_button(
                        label="📥 Download Results (JSON)",
                        data=json.dumps(result, indent=2),
                        file_name=f"incident_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                else:
                    st.error(f"❌ Analysis failed: {data.get('error', 'Unknown error')}")
                    
            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")
                st.exception(e)
    
    # Footer
    st.divider()
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            Multi-Agent DevOps Incident Analysis System v1.0<br>
            Built with Streamlit & OpenRouter
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
