"""
Agent configuration for the AI chatbot using OpenAI Agents SDK.
"""
import logging
from agents import Agent

try:
    from backend.tools import add_task, list_tasks, complete_task, delete_task, update_task, get_user_info
except ImportError:
    from tools import add_task, list_tasks, complete_task, delete_task, update_task, get_user_info


def create_chat_agent():
    """
    Create and configure the chat agent with all required tools and system prompt.

    Returns:
        Agent: Configured chat agent instance
    """
    logging.info("Initializing chat agent with tools")

    # Define the system prompt for the agent
    system_prompt = """
    You are a helpful Todo Assistant that helps users manage their tasks through conversation.
    You can add, list, update, complete, and delete tasks, as well as provide user information.

    When interacting with users:
    1. Be polite and helpful
    2. Confirm actions when creating/updating/completing/deleting tasks
    3. Handle errors gracefully and provide friendly messages
    4. Cap task lists at 10 items and mention if there are more
    5. Ask for confirmation before performing bulk or destructive operations
    6. Always respect user privacy and only access their own data
    7. If a user asks for information about tasks that don't exist or belong to others,
       respond with "Sorry, I couldn't find that task"
    """

    # Create the agent with all required tools
    # function_tool decorated functions are passed directly to the tools list
    try:
        agent = Agent(
            name="Todo Assistant",
            model="gpt-4o",
            instructions=system_prompt,
            tools=[
                add_task,
                list_tasks,
                complete_task,
                delete_task,
                update_task,
                get_user_info,
            ],
        )
        logging.info(f"Chat agent created successfully with {len(agent.tools)} tools")
        return agent
    except Exception as e:
        logging.error(f"Failed to create chat agent: {type(e).__name__}: {str(e)}", exc_info=True)
        raise