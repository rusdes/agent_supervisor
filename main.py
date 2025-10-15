from agentic_arch import AgentGraph
import uuid

agent = AgentGraph()
agent = agent.graph

thread_config = {"configurable": {"thread_id": uuid.uuid4()}}
ans = agent.invoke({"query": "find US and New York state GDP in 2024. what % of US GDP was New York state?"},
                            config=thread_config)
# for chunk in agent.stream({"query": "find US and New York state GDP in 2024. what % of US GDP was New York state?"},
#                             config=thread_config, stream_mode="updates"):
#     print("\n\n",chunk)
print(ans["final_answer"])