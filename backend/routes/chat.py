"""
Chat route definitions for the AI chatbot integration.
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from sqlmodel import select
from datetime import datetime
from agents import Runner
import logging

try:
    from backend.dependencies import get_current_user
    from backend.models import Message as MessageModel, Conversation as ConversationModel, Task
    from backend.agent import create_chat_agent
    from backend.tools import ChatContext
    from backend.db import async_session_maker
except ImportError:
    from dependencies import get_current_user
    from models import Message as MessageModel, Conversation as ConversationModel, Task
    from agent import create_chat_agent
    from tools import ChatContext
    from db import async_session_maker


# Define request/response schemas
class ChatRequest(BaseModel):
    """
    Request model for chat endpoint.
    """
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[int] = None


class ChatResponse(BaseModel):
    """
    Response model for chat endpoint.
    """
    conversation_id: int
    response: str
    tool_calls: List[dict]


# Create router
router = APIRouter(prefix="/api/{user_id}", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    user_id: str,
    request: ChatRequest,
    current_user: str = Depends(get_current_user)
):
    """
    Main chat endpoint that processes user messages and returns AI responses.

    Args:
        user_id: User ID from path parameter
        request: Chat request containing message and optional conversation ID
        current_user: Authenticated user ID string from session token

    Returns:
        ChatResponse: Response with conversation ID, AI response, and tool calls
    """
    logging.info(f"Chat request received - user_id: {user_id}, message length: {len(request.message)}, conversation_id: {request.conversation_id}")

    # Validate that the user_id in path matches the authenticated user
    if current_user != user_id:
        logging.warning(f"User ID mismatch - path: {user_id}, authenticated: {current_user}")
        raise HTTPException(status_code=403, detail="Forbidden: User ID mismatch")

    try:
        # Create a new async session for this request
        async with async_session_maker() as session:
            # Fetch or create conversation
            conversation = None
            if request.conversation_id:
                conversation_query = select(ConversationModel).where(
                    ConversationModel.id == request.conversation_id
                ).where(ConversationModel.user_id == user_id)
                conversation_result = await session.execute(conversation_query)
                conversation = conversation_result.scalar_one_or_none()

            # If no conversation found or no ID provided, create new one
            if not conversation:
                conversation = ConversationModel(
                    user_id=user_id,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                session.add(conversation)
                await session.commit()
                await session.refresh(conversation)
            else:
                # Update the updated_at timestamp
                conversation.updated_at = datetime.utcnow()
                session.add(conversation)
                await session.commit()

            # Store the user's message
            user_message = MessageModel(
                conversation_id=conversation.id,
                role="user",
                content=request.message,
                created_at=datetime.utcnow()
            )
            session.add(user_message)
            await session.commit()

            # Load conversation history (last 50 messages)
            history_query = select(MessageModel).where(
                MessageModel.conversation_id == conversation.id
            ).order_by(MessageModel.created_at.asc()).limit(50)
            history_result = await session.execute(history_query)
            messages = history_result.scalars().all()

            # Build message history for the agent
            message_history = [
                {"role": msg.role, "content": msg.content}
                for msg in messages
            ]
            logging.info(f"Message history built with {len(message_history)} messages")

            # Create the agent
            logging.info("Creating chat agent")
            agent = create_chat_agent()

            # Create context for tools (passed as dataclass, SDK wraps automatically)
            chat_context = ChatContext(user_id=user_id, db_session=session)
            logging.info(f"Running agent with {len(message_history)} messages in history")

            # Run the agent with just the latest user message
            # The OpenAI Agents SDK expects a string input, not message history
            latest_message = request.message
            logging.info(f"Latest message: {latest_message[:100]}")

            # Run the agent with the message history (Runner.run is a classmethod)
            result = await Runner.run(
                starting_agent=agent,
                input=latest_message,
                context=chat_context,
            )

            # Extract the final response
            response_text = result.final_output
            logging.info(f"Agent completed - response length: {len(response_text) if response_text else 0}")

            # Store the assistant's response
            assistant_message = MessageModel(
                conversation_id=conversation.id,
                role="assistant",
                content=response_text,
                created_at=datetime.utcnow()
            )
            session.add(assistant_message)
            await session.commit()

            # Prepare response
            return ChatResponse(
                conversation_id=conversation.id,
                response=response_text,
                tool_calls=[]  # For now, return empty tool calls list
            )

    except Exception as e:
        # Log the error for debugging with full stack trace
        logging.error(f"Chat endpoint error for user {user_id}: {type(e).__name__}: {str(e)}", exc_info=True)

        # Return a friendly error message to the user
        return ChatResponse(
            conversation_id=request.conversation_id or 0,
            response="I'm having trouble right now. Please try again shortly.",
            tool_calls=[]
        )


@router.get("/conversations", response_model=Optional[int])
async def get_latest_conversation(
    user_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Get the most recent conversation for the user.

    Args:
        user_id: User ID from path parameter
        current_user: Authenticated user ID string from session token

    Returns:
        Optional[int]: ID of the most recent conversation or None
    """
    # Validate that the user_id in path matches the authenticated user
    if current_user != user_id:
        raise HTTPException(status_code=403, detail="Forbidden: User ID mismatch")

    try:
        async with async_session_maker() as session:
            # Query for the most recent conversation
            query = select(ConversationModel).where(
                ConversationModel.user_id == user_id
            ).order_by(ConversationModel.updated_at.desc()).limit(1)

            result = await session.execute(query)
            conversation = result.scalar_one_or_none()

            return conversation.id if conversation else None

    except Exception as e:
        logging.error(f"Get latest conversation error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/conversations/{conversation_id}/messages", response_model=List[dict])
async def get_conversation_messages(
    user_id: str,
    conversation_id: int,
    current_user: str = Depends(get_current_user)
):
    """
    Get messages for a specific conversation.

    Args:
        user_id: User ID from path parameter
        conversation_id: Conversation ID from path parameter
        current_user: Authenticated user ID string from session token

    Returns:
        List[dict]: List of messages in the conversation
    """
    # Validate that the user_id in path matches the authenticated user
    if current_user != user_id:
        raise HTTPException(status_code=403, detail="Forbidden: User ID mismatch")

    try:
        async with async_session_maker() as session:
            # Verify that the conversation belongs to the user
            conversation_query = select(ConversationModel).where(
                ConversationModel.id == conversation_id
            ).where(ConversationModel.user_id == user_id)

            conversation_result = await session.execute(conversation_query)
            conversation = conversation_result.scalar_one_or_none()

            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")

            # Get messages for the conversation
            messages_query = select(MessageModel).where(
                MessageModel.conversation_id == conversation_id
            ).order_by(MessageModel.created_at.asc())

            messages_result = await session.execute(messages_query)
            messages = messages_result.scalars().all()

            # Convert messages to dictionary format
            message_list = [
                {
                    "id": msg.id,
                    "role": msg.role,
                    "content": msg.content,
                    "created_at": msg.created_at.isoformat()
                }
                for msg in messages
            ]

            return message_list

    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Get conversation messages error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")