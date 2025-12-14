"""Knowledge base for common DevOps issues and remediation steps."""

# Knowledge base of common issues, root causes, and remediation steps
KNOWLEDGE_BASE = {
    "database": {
        "connection_timeout": {
            "symptoms": ["timeout", "connection failed", "cannot connect to database"],
            "root_causes": [
                "Database server is down or unreachable",
                "Network connectivity issues",
                "Connection pool exhausted",
                "Firewall blocking connection",
                "Database authentication failure"
            ],
            "remediation_steps": [
                "Check database server status and logs",
                "Verify network connectivity to database host",
                "Review connection pool configuration and increase max connections if needed",
                "Check firewall rules for database port (commonly 3306, 5432, 1433)",
                "Verify database credentials and permissions",
                "Restart application with new connection pool",
                "Consider implementing connection retry logic with exponential backoff"
            ],
            "prevention": [
                "Implement connection health checks",
                "Set up database monitoring and alerting",
                "Configure connection pool limits appropriately",
                "Use connection pooling best practices"
            ],
            "severity": "high",
            "impact": "Application unable to access data, service degradation or outage"
        },
        "query_failed": {
            "symptoms": ["query failed", "syntax error", "table does not exist", "column not found"],
            "root_causes": [
                "Database schema mismatch",
                "Missing database migrations",
                "SQL syntax errors",
                "Incorrect database version",
                "Table or column renamed/deleted"
            ],
            "remediation_steps": [
                "Verify database schema matches application expectations",
                "Run pending database migrations",
                "Review recent code changes for SQL queries",
                "Check database version compatibility",
                "Rollback to previous working version if needed",
                "Restore database from backup if schema corruption"
            ],
            "prevention": [
                "Implement automated database migration testing",
                "Use database version control",
                "Test migrations in staging before production"
            ],
            "severity": "high",
            "impact": "Data access failures, potential data corruption"
        }
    },
    "application": {
        "null_pointer": {
            "symptoms": ["NullPointerException", "null reference", "object has no attribute", "cannot read property of null"],
            "root_causes": [
                "Uninitialized variable or object",
                "Missing null checks",
                "Unexpected null response from API/database",
                "Race condition in initialization",
                "Configuration not loaded properly"
            ],
            "remediation_steps": [
                "Identify the exact line and variable causing the null reference",
                "Add null checks and defensive programming",
                "Review initialization order of components",
                "Check if required configuration is loaded",
                "Verify external dependencies are available",
                "Add proper error handling and fallbacks",
                "Deploy hotfix with null safety improvements"
            ],
            "prevention": [
                "Use static analysis tools to detect potential null references",
                "Implement null safety patterns (Optional, Maybe types)",
                "Add comprehensive unit tests",
                "Use strict null checking in TypeScript/Kotlin/etc"
            ],
            "severity": "critical",
            "impact": "Application crashes, service unavailability"
        },
        "memory_high": {
            "symptoms": ["high memory usage", "out of memory", "memory leak", "heap exhausted"],
            "root_causes": [
                "Memory leak in application code",
                "Insufficient memory allocation",
                "Large object retained in memory",
                "Caching without eviction policy",
                "Unbounded data structures"
            ],
            "remediation_steps": [
                "Identify memory-consuming processes/objects",
                "Analyze heap dump to find memory leaks",
                "Review recent code changes for resource leaks",
                "Increase memory allocation if legitimate high usage",
                "Implement proper object disposal and cleanup",
                "Add memory limits and eviction policies to caches",
                "Restart service to free memory (short-term)",
                "Profile application to identify leak source"
            ],
            "prevention": [
                "Implement memory monitoring and alerts",
                "Use memory profiling tools regularly",
                "Set proper cache size limits",
                "Review resource management in code reviews"
            ],
            "severity": "high",
            "impact": "Performance degradation, potential crashes"
        }
    },
    "configuration": {
        "missing_config": {
            "symptoms": ["configuration missing", "environment variable not set", "API key not found", "config file not found"],
            "root_causes": [
                "Environment variables not set",
                "Configuration file missing or misplaced",
                "Deployment process didn't copy config",
                "Different environment expectations",
                "Secrets not injected properly"
            ],
            "remediation_steps": [
                "Verify all required environment variables are set",
                "Check configuration file path and permissions",
                "Review deployment checklist for configuration steps",
                "Update environment-specific configs",
                "Re-deploy with correct configuration",
                "Validate configuration before application starts",
                "Add configuration validation at startup"
            ],
            "prevention": [
                "Use configuration validation at startup",
                "Document all required configuration",
                "Use configuration management tools",
                "Implement fail-fast for missing critical config"
            ],
            "severity": "medium",
            "impact": "Feature unavailability, degraded functionality"
        }
    },
    "network": {
        "api_timeout": {
            "symptoms": ["timeout", "request timed out", "no response", "connection timeout"],
            "root_causes": [
                "External API is slow or down",
                "Network latency issues",
                "Timeout configured too low",
                "API rate limiting",
                "DNS resolution failures"
            ],
            "remediation_steps": [
                "Check external service status page",
                "Verify network connectivity to endpoint",
                "Increase timeout if appropriate",
                "Implement retry logic with exponential backoff",
                "Add circuit breaker pattern",
                "Check for rate limiting headers",
                "Consider caching API responses",
                "Implement fallback to cached data"
            ],
            "prevention": [
                "Monitor external API health",
                "Implement timeout and retry best practices",
                "Use circuit breaker for external services",
                "Set up alerts for high failure rates"
            ],
            "severity": "medium",
            "impact": "Dependent feature unavailability"
        }
    },
    "authentication": {
        "auth_failed": {
            "symptoms": ["authentication failed", "unauthorized", "invalid credentials", "token expired"],
            "root_causes": [
                "Expired authentication tokens",
                "Invalid credentials",
                "Authentication service down",
                "Token signing key rotated",
                "Misconfigured auth middleware"
            ],
            "remediation_steps": [
                "Verify authentication service is running",
                "Check if tokens need refresh",
                "Validate credentials are correct",
                "Review auth service logs for errors",
                "Update token signing keys if rotated",
                "Restart auth service if needed",
                "Implement token refresh logic"
            ],
            "prevention": [
                "Implement automatic token refresh",
                "Monitor auth service health",
                "Set up alerts for auth failures",
                "Use proper session management"
            ],
            "severity": "high",
            "impact": "Users unable to access system"
        }
    }
}

def search_knowledge_base(issue_category: str, keywords: list) -> dict:
    """Search knowledge base for relevant remediation info.
    
    Args:
        issue_category: Category of issue (database, application, etc.)
        keywords: Keywords from error analysis
        
    Returns:
        Relevant knowledge base entry or None
    """
    category_data = KNOWLEDGE_BASE.get(issue_category.lower(), {})
    
    # Search within category for matching symptoms
    for issue_type, issue_data in category_data.items():
        symptoms = issue_data.get("symptoms", [])
        for keyword in keywords:
            for symptom in symptoms:
                if keyword.lower() in symptom.lower() or symptom.lower() in keyword.lower():
                    return {
                        "issue_type": issue_type,
                        **issue_data
                    }
    
    return None

def get_all_categories():
    """Get all available categories in knowledge base."""
    return list(KNOWLEDGE_BASE.keys())
