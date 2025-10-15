from typing import Literal
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.prebuilt import create_react_agent
from langchain.chat_models import init_chat_model
from prompts import MATH_AGENT_PROMPT, SUPERVISOR_AGENT_PROMPT
from react_agent import ReactAgent
from schemas import State, SupervisorOutput
from langgraph.graph import END, START, StateGraph
from tools import math_tools, research_tools
from langgraph.store.memory import InMemoryStore
from langgraph.checkpoint.memory import InMemorySaver

# Load environment variables from .env file
load_dotenv()

class AgentGraph:
    def __init__(self):
        self.llm = init_chat_model(model="anthropic:claude-3-haiku-20240307")
        self.graph = StateGraph(State)
        self.build_graph(self.graph)

    def build_graph(self, graph: StateGraph):
        graph.add_node("research_agent", self.research_agent)
        graph.add_node("math_agent", self.math_agent)
        graph.add_node("supervisor", self.supervisor)
        
        graph.add_edge(START, "supervisor")
        graph.add_edge("math_agent", "supervisor")
        graph.add_edge("research_agent", "supervisor")
        graph.add_conditional_edges("supervisor", self.conditional_edge)

        # We need this because we want to enable threads (conversations)
        checkpointer = InMemorySaver()
        # We need this because we want to enable across-thread memory
        in_memory_store = InMemoryStore()
        # Compile the graph with the checkpointer and store
        self.graph = graph.compile(checkpointer=checkpointer, store=in_memory_store)

    def math_agent(self, state: State):
        math_agent = create_react_agent(
            model = self.llm,
            tools=math_tools,
            prompt=MATH_AGENT_PROMPT,
        )
        result = math_agent.invoke({"messages": [{"role": "user", "content": state["worker_message"]}]})
        last_message = result["messages"][-1]
        return {"messages": [HumanMessage(content=last_message.content)]}
    
    def research_agent(self, state: State):
        research_agent = ReactAgent(
            tools=research_tools,
        ).graph
        
        result = research_agent.invoke({"messages": [{"role": "user", "content": state["worker_message"]}]})
        last_message = result["messages"][-1]
        return {"messages": [HumanMessage(content=last_message.content)]}
    
    def supervisor(self, state: State):
        supervisor_llm = self.llm.with_structured_output(SupervisorOutput)
        result = supervisor_llm.invoke([{"role": "system", "content": SUPERVISOR_AGENT_PROMPT}] + state["messages"] + [{"role": "user", "content": "To remind you, this is the user's query: " + state["query"]}])

        if result.done:
            return {"final_answer": result.final_answer}
        elif result.worker == "math":
            return {"worker_message": result.instructions_for_worker, "messages": [AIMessage(content=result.reasoning)], "worker": "math"}
        elif result.worker == "research":
            return {"worker_message": result.instructions_for_worker, "messages": [AIMessage(content=result.reasoning)], "worker": "research"}

    def conditional_edge(self, state: State) -> Literal["math_agent", "research_agent", "__end__"]:
        if state.get("final_answer", False):
            return END
        elif state["worker"] == "math":
            return "math_agent"
        elif state["worker"] == "research":
            return "research_agent"
        return END
    
    def visualize_graph(self):
        image = self.graph.get_graph().draw_mermaid_png()
        with open("diagram.png", "wb") as f:
            f.write(image)

agent = AgentGraph()
agent.visualize_graph()