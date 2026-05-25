"""LLM provider switcher."""
import os


def get_llm(temperature: float = 0.0):
    """Get the configured LLM."""
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()
    
    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model="claude-3-5-sonnet-20241022", temperature=temperature)
    else:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4-turbo", temperature=temperature)
