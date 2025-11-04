"""Main entry point for the Langfuse Demo application."""

import sys
from pathlib import Path

from langfuse_demo.agents.chat_agent import ChatAgent
from langfuse_demo.config import Config
from langfuse_demo.utils.langfuse_setup import initialize_langfuse, print_trace_url


def print_banner():
    """Print welcome banner."""
    print("\n" + "=" * 60)
    print("  LangGraph + Langfuse Demo - Chat Application")
    print("=" * 60)
    print("\nThis demo shows how to track LangGraph execution traces")
    print("including which nodes were activated during execution.\n")


def check_env_file():
    """Check if .env file exists and guide user if not."""
    env_path = Path(__file__).parent.parent.parent / ".env"
    if not env_path.exists():
        print("❌ Error: .env file not found!")
        print("\nPlease create a .env file in the project root:")
        print(f"   cp .env.example .env")
        print("\nThen edit .env and add your API keys:")
        print("   - LANGFUSE_PUBLIC_KEY")
        print("   - LANGFUSE_SECRET_KEY")
        print("   - OPENAI_API_KEY")
        print("\nGet Langfuse keys from: https://cloud.langfuse.com")
        print("Get OpenAI key from: https://platform.openai.com/api-keys\n")
        return False
    return True


def validate_config():
    """Validate configuration and guide user if missing variables."""
    is_valid, missing = Config.validate()
    if not is_valid:
        print("❌ Error: Missing required environment variables:")
        for var in missing:
            print(f"   - {var}")
        print("\nPlease update your .env file with the missing values.\n")
        return False

    # Set environment variables for libraries
    Config.set_environment_variables()
    return True


def run_interactive_chat():
    """Run an interactive chat session with the agent."""
    print_banner()

    # Check for .env file
    if not check_env_file():
        sys.exit(1)

    # Validate configuration
    if not validate_config():
        sys.exit(1)

    try:
        # Initialize Langfuse
        print(
            "Initializing Langfuse...",
            Config.LANGFUSE_BASE_URL,
            Config.LANGFUSE_PUBLIC_KEY,
            Config.LANGFUSE_SECRET_KEY,
        )
        langfuse_handler = initialize_langfuse(
            secret_key=Config.LANGFUSE_SECRET_KEY,
            public_key=Config.LANGFUSE_PUBLIC_KEY,
            host=Config.LANGFUSE_BASE_URL,
        )

        # Initialize chat agent
        print("Initializing chat agent...")
        agent = ChatAgent(model="gpt-4o", temperature=0.2)
        print("✓ Chat agent ready\n")

        print("=" * 60)
        print("  Chat Session Started")
        print("=" * 60)
        print("\nType your messages below. Commands:")
        print("  - 'quit' or 'exit': End the session")
        print("  - 'clear': Clear conversation history")
        print("\nAll conversations are traced in Langfuse for analysis.\n")

        conversation_count = 0

        while True:
            try:
                # Get user input
                user_input = input("\n👤 You: ").strip()

                # Check for exit commands
                if user_input.lower() in ["quit", "exit", "q"]:
                    print(
                        "\n👋 Goodbye! Check Langfuse for your conversation traces.\n"
                    )
                    break

                # Skip empty input
                if not user_input:
                    continue

                # Get response from agent
                print("\n🤖 Assistant: ", end="", flush=True)
                response = agent.chat(user_input, callback_handler=langfuse_handler)
                print(response)

                conversation_count += 1

                # Print trace info periodically
                if conversation_count % 3 == 0:
                    print(f"\n💡 Tip: View your traces at {Config.LANGFUSE_BASE_URL}")

            except KeyboardInterrupt:
                print("\n\n👋 Session interrupted. Goodbye!\n")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                print("Continuing chat session...\n")

        # Final message
        print("\n" + "=" * 60)
        print(f"  Total messages: {conversation_count}")
        print(f"  View all traces: {Config.LANGFUSE_BASE_URL}")
        print("=" * 60 + "\n")

    except Exception as e:
        print(f"\n❌ Fatal error: {e}\n")
        sys.exit(1)


def main():
    """Main entry point."""
    run_interactive_chat()


if __name__ == "__main__":
    main()
