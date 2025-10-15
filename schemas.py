from typing import Optional, Literal
from pydantic import BaseModel, Field
from langgraph.graph import MessagesState

class State(MessagesState):
    worker_message: str
    query: str
    final_answer: Optional[str]
    worker: str

class SupervisorOutput(BaseModel):
    worker: Optional[Literal["math", "research"]] = Field(description="The worker agent to send task to next. 'math' for math agent and 'research' for research agent.")
    done: bool = Field(description="Whether the original user query has been answered.")
    final_answer: Optional[str] = Field(description="The final answer to the user's query. Only set this if the user's query has been answered.")
    reasoning: str = Field(description="The reasoning behind your decision.")
    instructions_for_worker: Optional[str] = Field(description="Detailed instructions to send to the worker agent. Should only have information and instructions of the next step. DO NOT TELL THE RESEARCH AGENT TO DO MATH. ONLY GIVE THE AGENTS JUST ENOUGH INFORMATION TO COMPLETE THEIR OWN TASK.")
