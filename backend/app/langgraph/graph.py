from langgraph.graph import StateGraph, END
from typing import TypedDict


class AgentState(TypedDict):
    user_input: str
    intent: str
    tools: list[str]
    result: str
    response: str


def input_parser(state: AgentState) -> AgentState:
    state['intent'] = 'log_interaction'
    state['tools'] = ['log_interaction']
    return state


def tool_selection(state: AgentState) -> AgentState:
    return state


def tool_execution(state: AgentState) -> AgentState:
    state['result'] = 'Interaction captured successfully.'
    return state


def validation(state: AgentState) -> AgentState:
    return state


def ai_response(state: AgentState) -> AgentState:
    state['response'] = f"AI response: {state['result']}"
    return state


workflow = StateGraph(AgentState)
workflow.add_node('input_parser', input_parser)
workflow.add_node('intent_detection', tool_selection)
workflow.add_node('tool_selection', tool_selection)
workflow.add_node('tool_execution', tool_execution)
workflow.add_node('validation', validation)
workflow.add_node('ai_response', ai_response)
workflow.add_edge('input_parser', 'intent_detection')
workflow.add_edge('intent_detection', 'tool_selection')
workflow.add_edge('tool_selection', 'tool_execution')
workflow.add_edge('tool_execution', 'validation')
workflow.add_edge('validation', 'ai_response')
workflow.add_edge('ai_response', END)
app_graph = workflow.compile()
