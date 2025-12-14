"""Quick test to verify the setup is working."""
from config import Config
from agents.orchestrator import OrchestratorAgent

def test_setup():
    """Test basic setup."""
    print("🔍 Testing setup...")
    
    # Test 1: Config validation
    print("\n1. Checking configuration...")
    try:
        Config.validate()
        print(f"   ✅ OpenRouter API key configured")
        print(f"   ✅ Using model: {Config.OPENROUTER_MODEL}")
    except ValueError as e:
        print(f"   ❌ Configuration error: {e}")
        return False
    
    # Test 2: Initialize orchestrator
    print("\n2. Initializing orchestrator...")
    try:
        orchestrator = OrchestratorAgent()
        print(f"   ✅ Orchestrator initialized")
    except Exception as e:
        print(f"   ❌ Orchestrator error: {e}")
        return False
    
    # Test 3: Process sample log
    print("\n3. Testing with sample log...")
    sample_log = """
2024-12-11 14:25:32 ERROR Connection to database failed: timeout after 30s
2024-12-11 14:25:33 ERROR Failed to execute query: table 'users' does not exist
2024-12-11 14:25:34 CRITICAL Application crash - NullPointerException in auth module
"""
    
    try:
        result = orchestrator.process({"logs": sample_log})
        if result["status"] == "success":
            data = result["data"]
            log_data = data["outputs"]["log_analysis"]["data"]
            print(f"   ✅ Analysis completed")
            print(f"   ✅ Found {log_data['critical_count']} errors")
            print(f"   ✅ Summary: {log_data['analysis']['summary'][:100]}...")
        else:
            print(f"   ❌ Analysis failed: {data.get('error', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"   ❌ Processing error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n✅ All tests passed! System is ready to use.")
    print("\n🚀 Run: streamlit run app.py")
    return True

if __name__ == "__main__":
    test_setup()
