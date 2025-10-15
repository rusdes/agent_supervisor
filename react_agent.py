from typing import Literal
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.graph import START, MessagesState, StateGraph, END

from prompts import REACT_AGENT_PROMPT

class ReactAgent:
    def __init__(self, tools = []):
        self.llm = init_chat_model(model="anthropic:claude-3-haiku-20240307")
        self.tools = tools

        self.llm = self.llm.bind_tools(self.tools)       
        self.tool_call_by_name = {tool.name: tool for tool in self.tools}
        self.graph = StateGraph(MessagesState)
        self.build_model(self.graph)

    def build_model(self, graph: StateGraph):
        graph.add_node("agent", self.agent)
        graph.add_node("tool_handler", self.tool_handler)
        graph.add_edge(START, "agent")
        graph.add_conditional_edges("agent", self.should_continue)
        graph.add_edge("tool_handler", "agent")
        self.graph = graph.compile()

    def agent(self, state: MessagesState):
        response = self.llm.invoke([SystemMessage(content=REACT_AGENT_PROMPT)] + state["messages"])

        return {"messages": response}

    def tool_handler(self, state: MessagesState):
        result = []
        if hasattr(state["messages"][-1], "tool_calls"): 
            for tool_call in state["messages"][-1].tool_calls:
                tool = self.tool_call_by_name[tool_call["name"]]
                observation = tool.invoke(tool_call["args"])
                result.append(ToolMessage(content=observation, tool_call_id=tool_call["id"]))
        return {"messages": result}

    def should_continue(self, state: MessagesState) -> Literal["__end__", "tool_handler"]:
        last = state["messages"][-1]
        # Only route to tools if the last assistant message contains tool calls
        if isinstance(last, AIMessage) and getattr(last, "tool_calls", None):
            return "tool_handler"
        return END

    def show_diagram(self):
        image = self.graph.get_graph().draw_mermaid_png()
        with open("react_agent.png", "wb") as f:
            f.write(image)

agent = ReactAgent()
agent.show_diagram()