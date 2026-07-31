import sys

from langchain_core.messages import AIMessage, ToolMessage

from agent import build_agent


def extract_final_response(result: dict) -> str:
    """
    Extract clean text from the final AI message.

    Gemini may return either:
    - a normal string
    - a list of content blocks
    """

    messages = result.get("messages", [])

    for message in reversed(messages):
        if isinstance(message, AIMessage):
            content = message.content

            # Normal string response
            if isinstance(content, str):
                return content

            # Gemini content-block response
            if isinstance(content, list):
                text_parts = []

                for block in content:
                    if isinstance(block, dict):
                        text = block.get("text")

                        if text:
                            text_parts.append(text)

                    elif isinstance(block, str):
                        text_parts.append(block)

                if text_parts:
                    return "\n".join(text_parts)

            return str(content)

    return "The agent completed execution but returned no final message."


def display_execution_summary(result: dict) -> None:
    """
    Display tool calls and tool outputs for demo visibility.
    """

    messages = result.get("messages", [])

    print("\n" + "=" * 60)
    print("AGENT EXECUTION HISTORY")
    print("=" * 60)

    for message in messages:
        if isinstance(message, AIMessage) and message.tool_calls:
            for tool_call in message.tool_calls:
                print(f"\nTool selected: {tool_call['name']}")
                print(f"Arguments: {tool_call.get('args', {})}")

        elif isinstance(message, ToolMessage):
            print(f"\nTool result ({message.name}):")
            print(message.content)


def main() -> None:
    """
    Run the autonomous spreadsheet agent.
    """

    print("=" * 60)
    print("AGENTIC SPREADSHEET AUTOMATION AGENT")
    print("=" * 60)

    default_prompt = (
        "Create a sample employee CSV with 20 realistic records "
        "and import it into Microsoft Excel and Google Sheets."
    )

    user_prompt = input(
        "\nEnter your instruction\n"
        f"Press Enter for default prompt:\n{default_prompt}\n\n> "
    ).strip()

    if not user_prompt:
        user_prompt = default_prompt

    print("\nAgent received instruction:")
    print(user_prompt)

    try:
        agent = build_agent()

        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": user_prompt,
                    }
                ]
            },
            config={
                "recursion_limit": 15,
            },
        )

        display_execution_summary(result)

        final_response = extract_final_response(result)

        print("\n" + "=" * 60)
        print("FINAL AGENT REPORT")
        print("=" * 60)
        print(final_response)

    except KeyboardInterrupt:
        print("\nAgent execution cancelled by user.")
        sys.exit(1)

    except Exception as error:
        print("\nAgent execution failed.")
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()