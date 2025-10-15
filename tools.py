from langchain_tavily import TavilySearch
from langchain_core.tools import tool

@tool
def search(query: str) -> str:
    """Search the web for the query"""
    web_search = TavilySearch(max_results=3)
    web_search_results = web_search.invoke(query)
    return web_search_results["results"][0]["content"]

@tool
def add(a: float, b: float):
    """Add two numbers."""
    return a + b

@tool
def multiply(a: float, b: float):
    """Multiply two numbers."""
    return a * b

@tool
def divide(a: float, b: float):
    """Divide two numbers."""
    return a / b

math_tools = [multiply, divide, add]
research_tools = [search]