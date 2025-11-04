# LangGraph + Langfuse Demo

A demo project showcasing how to track LangGraph execution with Langfuse, including which nodes were activated during each execution.

## Features

- **Tool-Enabled Chat Agent**: Built with LangGraph's StateGraph with tool support
- **Stock Price Checking**: Query stock prices (mock data for demo)
- **Weather Checking**: Get weather information (mock data for demo)
- **Automatic Tracing**: Track all LangGraph executions in Langfuse
- **Node Tracking**: See which nodes were activated during execution, including tool calls
- **Tool Node Visibility**: Tool invocations are tracked as separate nodes in Langfuse
- **Modular Architecture**: Clean separation of concerns for scalability
- **Interactive CLI**: Chat interface for testing and demonstration

## Prerequisites

- **Python 3.11+** (required by LangGraph)
- **Poetry** for dependency management
- **Langfuse Account**: Get free API keys at [cloud.langfuse.com](https://cloud.langfuse.com)
- **OpenAI API Key**: Get from [platform.openai.com](https://platform.openai.com/api-keys)

## Installation

### 1. Install Poetry (if not already installed)

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### 2. Clone or navigate to the project directory

```bash
cd langfuse_demo
```

### 3. Install dependencies

```bash
poetry install
```

This will create a virtual environment and install all required packages.

### 4. Set up environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```bash
# Langfuse Configuration
LANGFUSE_PUBLIC_KEY=pk-lf-...  # From https://cloud.langfuse.com
LANGFUSE_SECRET_KEY=sk-lf-...  # From https://cloud.langfuse.com
LANGFUSE_BASE_URL=https://cloud.langfuse.com  # Or US: https://us.cloud.langfuse.com

# OpenAI Configuration
OPENAI_API_KEY=sk-proj-...  # From https://platform.openai.com/api-keys
```

**Getting API Keys:**

- **Langfuse**: Sign up at [cloud.langfuse.com](https://cloud.langfuse.com), create a project, and get keys from project settings
- **OpenAI**: Sign up at [platform.openai.com](https://platform.openai.com), navigate to API keys section

## Usage

### Running the Chat Application

Activate the Poetry environment and run the application:

```bash
poetry run langfuse-demo
```

Or activate the shell first:

```bash
poetry shell
langfuse-demo
```

### Using the Chat Interface

Once running, you'll see an interactive chat interface:

```
============================================================
  LangGraph + Langfuse Demo - Chat Application
============================================================

Type your messages below. Commands:
  - 'quit' or 'exit': End the session
  - 'clear': Clear conversation history

👤 You: What is Langfuse?
🤖 Assistant: Langfuse is an open-source observability platform...

👤 You: What's the stock price for AAPL?
🤖 Assistant: Stock price for AAPL: $178.50 (mock data)

👤 You: What's the weather in San Francisco?
🤖 Assistant: Weather in San Francisco: 72°F, Sunny (mock data)
```

The agent will automatically use the appropriate tools when you ask about stock prices or weather.

### Viewing Traces in Langfuse

After each conversation, traces are automatically sent to Langfuse. View them at:

- **EU Region**: https://cloud.langfuse.com
- **US Region**: https://us.cloud.langfuse.com

In the Langfuse UI, you can:

- **View execution traces** with detailed timing information
- **See which LangGraph nodes** were activated (chatbot node, tools node)
- **Track tool invocations** as separate nodes in the trace
- **Inspect LLM calls** including prompts and responses
- **See tool inputs/outputs** for debugging
- **Track token usage** and costs
- **Analyze conversation patterns** across multiple sessions

## Project Structure

```
langfuse_demo/
├── pyproject.toml              # Poetry configuration
├── README.md                   # This file
├── .env.example                # Template for environment variables
├── .env                        # Your actual API keys (not in git)
├── .gitignore                  # Git ignore rules
└── src/
    └── langfuse_demo/
        ├── __init__.py
        ├── main.py             # CLI entry point
        ├── config.py           # Configuration management
        ├── agents/
        │   ├── __init__.py
        │   └── chat_agent.py   # LangGraph chat agent with tools
        ├── tools/
        │   ├── __init__.py
        │   ├── stock_tools.py  # Stock price checking tool
        │   └── weather_tools.py # Weather checking tool
        └── utils/
            ├── __init__.py
            └── langfuse_setup.py   # Langfuse initialization
```

## How It Works

### 1. LangGraph Agent with Tools

The chat agent is built using LangGraph's `StateGraph` with tool support:

```python
# Define state with message history
class State(TypedDict):
    messages: Annotated[list, add_messages]

# Build graph with tools
tools = [check_stock_price, check_weather]
llm_with_tools = llm.bind_tools(tools)

graph_builder = StateGraph(State)
graph_builder.add_node("chatbot", chatbot_function)
graph_builder.add_node("tools", ToolNode(tools))  # Separate tool node for Langfuse tracking

# Add conditional routing
graph_builder.add_conditional_edges(
    "chatbot",
    should_continue,  # Check if tools were called
    {"tools": "tools", "__end__": END}
)
graph_builder.add_edge("tools", "chatbot")  # Loop back after tool execution

graph = graph_builder.compile()
```

**Graph Flow:**
1. User message → `chatbot` node (LLM decides if tools are needed)
2. If tools needed → `tools` node (executes tools, tracked separately in Langfuse)
3. Tool results → back to `chatbot` node (LLM formulates response)
4. Final response → END

### 2. Langfuse Integration

Tracing is enabled via the Langfuse callback handler with explicit credentials:

```python
from langfuse.callback import CallbackHandler

langfuse_handler = CallbackHandler(
    secret_key=Config.LANGFUSE_SECRET_KEY,
    public_key=Config.LANGFUSE_PUBLIC_KEY,
    host=Config.LANGFUSE_BASE_URL
)

# Add to graph invocation
result = graph.invoke(
    {"messages": [HumanMessage(content=message)]},
    config={"callbacks": [langfuse_handler]}
)
```

### 3. Trace Visibility in Langfuse

Each execution creates a trace in Langfuse showing:

- **Nodes executed**: Which parts of your graph ran (chatbot, tools)
- **Tool invocations**: Separate tracking for each tool call
- **Timing**: How long each node took
- **LLM calls**: Full prompt and response details
- **Tool inputs/outputs**: What was passed to and returned from tools
- **Token usage**: Tokens consumed per call
- **Costs**: Estimated costs based on model pricing

## What You Can Track

With this setup, Langfuse automatically tracks:

- ✅ **Graph structure**: Entry points, nodes (chatbot + tools), and edges
- ✅ **Node activation**: Which nodes executed for each input
- ✅ **Tool calls**: When the agent decides to use tools and which ones
- ✅ **Tool execution**: Inputs, outputs, and timing for each tool call
- ✅ **LLM interactions**: All calls to OpenAI models
- ✅ **Message history**: Full conversation context
- ✅ **Performance metrics**: Latency, token usage, costs
- ✅ **Errors and exceptions**: Failed executions with stack traces

## Extending This Demo

### Adding More Agents

Create new agent files in `src/langfuse_demo/agents/`:

```python
# multi_agent.py
class MultiAgent:
    def __init__(self):
        self.graph = self._build_graph()

    def _build_graph(self):
        # Add multiple nodes, conditional edges, etc.
        pass
```

### Adding More Tools

Create new tool files in `src/langfuse_demo/tools/`:

```python
# calculator_tools.py
from langchain_core.tools import tool

@tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression.

    Args:
        expression: Mathematical expression to evaluate
    """
    try:
        result = eval(expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"
```

Then add the tool to your agent in `chat_agent.py`:

```python
from langfuse_demo.tools import check_stock_price, check_weather, calculate

self.tools = [check_stock_price, check_weather, calculate]
```

### Custom Scoring

Add scores to traces for evaluation:

```python
langfuse_client.score_current_trace(
    name="user-feedback",
    value=1,
    data_type="NUMERIC",
    comment="Helpful response"
)
```

## Troubleshooting

### Authentication Failed

If you see "Langfuse authentication failed":

1. Check that your `.env` file exists and has correct keys
2. Verify keys are from the correct project in Langfuse
3. Ensure `LANGFUSE_BASE_URL` matches your region (EU/US)

### Import Errors

If you get import errors:

```bash
# Reinstall dependencies
poetry install

# Or update Poetry lock file
poetry update
```

### Python Version

LangGraph requires Python 3.11+. Check your version:

```bash
python --version
```

If needed, install Python 3.11+ and recreate the environment:

```bash
poetry env use python3.11
poetry install
```

## Resources

- **Langfuse Documentation**: https://langfuse.com/docs
- **LangGraph Documentation**: https://langchain-ai.github.io/langgraph/
- **LangChain Integration**: https://langfuse.com/docs/integrations/langchain
- **Example Traces**: See the Langfuse UI after running the demo

## License

MIT License - feel free to use this as a template for your own projects!

## Contributing

This is a demo project, but suggestions and improvements are welcome! Feel free to:

- Report issues
- Submit pull requests
- Share your use cases

---

**Happy tracing! 🚀**
