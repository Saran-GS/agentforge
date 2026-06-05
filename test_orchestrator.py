from agents.orchestrator import run_pipeline

# Run the full pipeline with one task
result = run_pipeline(
    "Build a REST API for a todo app with user authentication"
)

# Print summary of all outputs
print("\n📊 FINAL RESULTS SUMMARY")
print("="*60)
print(f"Status    : {result['status']}")
print(f"PM Output : {result['pm_output'][:200]}...")
print(f"Arch      : {result['arch_output'][:200]}...")
print(f"Dev       : {result['dev_output'][:200]}...")
print(f"Review    : {result['review_output'][:200]}...")
print(f"Tests     : {result['test_output'][:200]}...")
print(f"Messages  : {len(result['messages'])} logged")