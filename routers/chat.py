"""
Chat API Router

REST API endpoints for managing chat sessions and messages.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.logging import get_logger
from database import get_db
from models import ChatSession
from schemas import (
    SessionCreate,
    SessionResponse,
    SessionDetailResponse,
    MessageCreate,
    MessageResponse,
    ChatResponse
)
from services.chat_service import ChatSessionService

logger = get_logger("chat_router")

router = APIRouter(prefix="/sessions", tags=["Chat Sessions"])


def get_chat_service(db: Session = Depends(get_db)) -> ChatSessionService:
    """Dependency to get chat service instance."""
    return ChatSessionService(db)


@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(
    session_data: SessionCreate = None,
    service: ChatSessionService = Depends(get_chat_service)
):
    """
    Create a new chat session.
    
    Optionally provide a title, model choice, and system prompt.
    """
    logger.info("Creating new chat session")
    db_session = service.create_session(session_data)
    
    return SessionResponse(
        id=db_session.id,
        title=db_session.title,
        model=db_session.model,
        created_at=db_session.created_at,
        updated_at=db_session.updated_at,
        message_count=len(db_session.messages),
        total_tokens=db_session.total_tokens,
        total_cost=db_session.total_cost
    )


@router.get("", response_model=List[SessionResponse])
def list_sessions(service: ChatSessionService = Depends(get_chat_service)):
    """
    List all chat sessions with summary information.
    """
    logger.debug("Listing all sessions")
    sessions = service.list_sessions()
    
    return [
        SessionResponse(
            id=s.id,
            title=s.title,
            model=s.model,
            created_at=s.created_at,
            updated_at=s.updated_at,
            message_count=len(s.messages),
            total_tokens=s.total_tokens,
            total_cost=s.total_cost
        )
        for s in sessions
    ]


@router.get("/{session_id}", response_model=SessionDetailResponse)
def get_session(
    session_id: str,
    service: ChatSessionService = Depends(get_chat_service)
):
    """
    Get a chat session with full message history and total cost.
    """
    logger.debug(f"Getting session: {session_id}")
    db_session = service.get_session(session_id)
    
    if not db_session:
        logger.warning(f"Session not found: {session_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    
    return SessionDetailResponse(
        id=db_session.id,
        title=db_session.title,
        model=db_session.model,
        created_at=db_session.created_at,
        updated_at=db_session.updated_at,
        messages=[
            MessageResponse(
                id=m.id,
                role=m.role,
                content=m.content,
                prompt_tokens=m.prompt_tokens or 0,
                completion_tokens=m.completion_tokens or 0,
                cost=m.cost or 0.0,
                created_at=m.created_at
            )
            for m in db_session.messages
        ],
        total_tokens=db_session.total_tokens,
        total_cost=db_session.total_cost
    )


@router.post("/{session_id}/messages", response_model=ChatResponse)
def send_message(
    session_id: str,
    message: MessageCreate,
    service: ChatSessionService = Depends(get_chat_service)
):
    """
    Send a message to the chat session and receive an AI response.
    
    Token usage and cost are tracked for each message.
    """
    logger.info(f"Sending message to session: {session_id}")
    
    try:
        assistant_msg = service.send_message(session_id, message.content)
        
        if assistant_msg is None:
            logger.warning(f"Session not found: {session_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found"
            )
        
        # Get updated session for totals
        db_session = service.get_session(session_id)
        
        return ChatResponse(
            message=MessageResponse(
                id=assistant_msg.id,
                role=assistant_msg.role,
                content=assistant_msg.content,
                prompt_tokens=assistant_msg.prompt_tokens,
                completion_tokens=assistant_msg.completion_tokens,
                cost=assistant_msg.cost,
                created_at=assistant_msg.created_at
            ),
            session_total_tokens=db_session.total_tokens,
            session_total_cost=db_session.total_cost
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: str,
    service: ChatSessionService = Depends(get_chat_service)
):
    """
    Delete a chat session and all its messages.
    """
    logger.info(f"Deleting session: {session_id}")
    
    if not service.delete_session(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    
    return None


@router.delete("/{session_id}/messages", status_code=status.HTTP_204_NO_CONTENT)
def clear_session_messages(
    session_id: str,
    service: ChatSessionService = Depends(get_chat_service)
):
    """
    Clear all messages from a session but keep the session itself.
    """
    logger.info(f"Clearing messages from session: {session_id}")
    
    if not service.clear_messages(session_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    
    return None
