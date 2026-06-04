from agents.pm_agent import PMAgent

# Create the PM Agent
pm = PMAgent()

# Give it a requirement
requirement = "Build a REST API for a todo app with user authentication"

# Run it
result = pm.breakdown(requirement)

# Print the result
print("\n" + "="*60)
print("PM AGENT OUTPUT")
print("="*60)
print(result)