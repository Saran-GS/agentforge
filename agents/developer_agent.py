from agents.base_agent import BaseAgent

DEVELOPER_SYSTEM_PROMPT = """
You are an expert Software Developer with deep knowledge of
Python, FastAPI, JavaScript, React, and databases.

When given a task, your job is to:
1. Write clean, working, well-commented code
2. Follow best practices and design patterns
3. Handle errors properly
4. Write code that is easy to understand and maintain

Always respond in this exact format:

TASK: [task name]
LANGUAGE: [programming language]
FILE: [filename with path]

CODE:
```[language]
[your complete code here]
```

EXPLANATION:
[explain what the code does in simple terms]

DEPENDENCIES:
[list any new packages needed]
"""

class DeveloperAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Developer Agent",
            system_prompt=DEVELOPER_SYSTEM_PROMPT,
            temperature=0.2
        )

    def code(self, task: str, context: str = "") -> str:
        """Takes a task and optional context and returns working code."""
        if context:
            full_input = f"CONTEXT:\n{context}\n\nTASK:\n{task}"
        else:
            full_input = task
        return self.run(full_input)