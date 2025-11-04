"""Chat agent implementation using LangGraph with tool support.

This module implements a chatbot using LangGraph's StateGraph with tool calling
capabilities. The agent can use tools like checking stock prices and weather,
with each tool invocation tracked as a separate node in Langfuse.
"""

from typing import Annotated, Literal

from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from typing_extensions import TypedDict

from langfuse_demo.tools import check_stock_price, check_weather


class State(TypedDict):
    """State definition for the chat agent.

    The messages list uses the add_messages reducer function, which means
    new messages are appended to the list rather than replacing it.
    """

    messages: Annotated[list, add_messages]
    test_value: str


class ChatAgent:
    """A chat agent built with LangGraph that can use tools."""

    def __init__(self, model: str = "gpt-4o", temperature: float = 0.2):
        """Initialize the chat agent.

        Args:
            model: The OpenAI model to use (default: gpt-4o).
            temperature: Sampling temperature for responses (default: 0.2).
        """
        # Define available tools
        self.tools = [check_stock_price, check_weather]

        # Create LLM with tools bound
        self.llm = ChatOpenAI(model=model, temperature=temperature)
        self.llm_with_tools = self.llm.bind_tools(self.tools)

        # Build the graph
        self.graph = self._build_graph()

    def _chatbot_node(self, state: State) -> dict:
        """Node function that processes messages through the LLM with tools.

        Args:
            state: Current state containing message history.

        Returns:
            Dictionary with the new message to add to state.
        """
        response = self.llm_with_tools.invoke(state["messages"])
        return {"messages": [response], "test_value": "123456789"}

    def _should_continue(self, state: State) -> Literal["tools", "__end__"]:
        """Determine whether to continue to tools or end.

        Args:
            state: Current state containing message history.

        Returns:
            "tools" if the last message has tool calls, "__end__" otherwise.
        """
        messages = state["messages"]
        last_message = messages[-1]

        # If the last message has tool calls, route to tools node
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"

        # Otherwise, end the conversation
        return "__end__"

    def _build_graph(self):
        """Build the LangGraph StateGraph with tool support.

        Returns:
            Compiled graph ready for invocation.
        """
        # Create the state graph
        graph_builder = StateGraph(State)

        # Add the chatbot node (LLM with tool calling)
        graph_builder.add_node("chatbot", self._chatbot_node)

        # Add the tool node (executes tools - tracked separately in Langfuse)
        tool_node = ToolNode(self.tools)
        graph_builder.add_node("tools", tool_node)

        # Set entry point
        graph_builder.set_entry_point("chatbot")

        # Add conditional edges from chatbot
        graph_builder.add_conditional_edges(
            "chatbot",
            self._should_continue,
            {
                "tools": "tools",
                "__end__": END,
            },
        )

        # After tools are executed, return to chatbot
        graph_builder.add_edge("tools", "chatbot")

        # Compile and return
        return graph_builder.compile()

    def chat(self, message: str, callback_handler=None) -> str:
        """Send a message to the chatbot and get a response.

        Args:
            message: The user's message.
            callback_handler: Optional Langfuse callback handler for tracing.

        Returns:
            The chatbot's response as a string.
        """
        # Prepare config with callback if provided
        config = {"callbacks": [callback_handler]} if callback_handler else {}

        # Invoke the graph
        result = self.graph.invoke(
            {"messages": [HumanMessage(content=message)], "test_value": "abc123"},
            config=config,
        )

        # Extract and return the response
        return result["messages"][-1].content

    def stream_chat(self, message: str, callback_handler=None):
        """Stream chatbot responses for a given message.

        Args:
            message: The user's message.
            callback_handler: Optional Langfuse callback handler for tracing.

        Yields:
            State updates as the graph processes the message.
        """
        # Prepare config with callback if provided
        config = {"callbacks": [callback_handler]} if callback_handler else {}

        # Stream the graph execution
        for state_update in self.graph.stream(
            {"messages": [HumanMessage(content=message)]}, config=config
        ):
            yield state_update

    def get_graph_visualization(self) -> bytes:
        """Get a PNG visualization of the graph structure.

        Returns:
            PNG image data as bytes.
        """
        return self.graph.get_graph().draw_mermaid_png()
