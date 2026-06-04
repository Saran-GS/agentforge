from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from config import GROQ_API_KEY, PRIMARY_MODEL

class BaseAgent:
    """
    Every agent in the system inherits from this class.
    It handles the Groq LLM connection and basic message sending.
    """

    def __init__(self, name: str, system_prompt: str, temperature: float = 0.3):
        self.name = name
        self.system_prompt = system_prompt

        # Connect to Groq LLM
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model=PRIMARY_MODEL,
            temperature=temperature
        )

    def run(self, user_message: str) -> str:
        """
        Send a message to the agent and get a response.
        user_message: the task or input for this agent
        returns: the agent's text response
        """
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=user_message)
        ]

        print(f"\n🤖 [{self.name}] thinking...")
        response = self.llm.invoke(messages)
        print(f"✅ [{self.name}] done.")

        return response.content