"""
Chat Session Service

Handles business logic for chat sessions and messages.
"""
from typing import List, Optional
from sqlalchemy.orm import Session

from core.logging import get_logger
from models import ChatSession, Message
from schemas import SessionCreate, SessionResponse, SessionDetailResponse, MessageResponse
from services.openai_service import get_openai_service


class ChatSessionService:
    """
    Service class for managing chat sessions and messages.
    
    Provides methods for creating, reading, and deleting
    chat sessions, as well as sending messages.
    """
    
    def __init__(self, db: Session):
        """
        Initialize the chat session service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.logger = get_logger("chat_service")
        self.openai_service = get_openai_service()
    
    def create_session(self, session_data: Optional[SessionCreate] = None) -> ChatSession:
        """
        Create a new chat session.
        
        Args:
            session_data: Optional session configuration
        
        Returns:
            Created ChatSession object
        """
        if session_data is None:
            session_data = SessionCreate()
        
        db_session = ChatSession(
            title=session_data.title,
            model=session_data.model or "gpt-5-nano"
        )
        self.db.add(db_session)
        self.db.commit()
        self.db.refresh(db_session)
        
        self.logger.info(f"Created session: {db_session.id} with model: {db_session.model}")
        
        # Add system prompt if provided
        if session_data.system_prompt:
            system_msg = Message(
                session_id=db_session.id,
                role="system",
                content=session_data.system_prompt
            )
            self.db.add(system_msg)
            self.db.commit()
            self.logger.debug(f"Added system prompt to session: {db_session.id}")
        
        return db_session
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """
        Get a session by ID.
        
        Args:
            session_id: UUID of the session
        
        Returns:
            ChatSession or None if not found
        """
        session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if session:
            self.logger.debug(f"Retrieved session: {session_id}")
        else:
            self.logger.warning(f"Session not found: {session_id}")
        return session
    
    def list_sessions(self) -> List[ChatSession]:
        """
        List all sessions ordered by last update.
        
        Returns:
            List of ChatSession objects
        """
        sessions = self.db.query(ChatSession).order_by(ChatSession.updated_at.desc()).all()
        self.logger.debug(f"Listed {len(sessions)} sessions")
        return sessions
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session and all its messages.
        
        Args:
            session_id: UUID of the session
        
        Returns:
            True if deleted, False if not found
        """
        session = self.get_session(session_id)
        if not session:
            return False
        
        self.db.delete(session)
        self.db.commit()
        self.logger.info(f"Deleted session: {session_id}")
        return True
    
    def clear_messages(self, session_id: str) -> bool:
        """
        Clear all messages from a session.
        
        Args:
            session_id: UUID of the session
        
        Returns:
            True if cleared, False if session not found
        """
        session = self.get_session(session_id)
        if not session:
            return False
        
        count = self.db.query(Message).filter(Message.session_id == session_id).delete()
        self.db.commit()
        self.logger.info(f"Cleared {count} messages from session: {session_id}")
        return True
    
    def send_message(self, session_id: str, content: str) -> Optional[Message]:
        """
        Send a message and get AI response.
        
        Args:
            session_id: UUID of the session
            content: User message content
        
        Returns:
            Assistant Message object or None if session not found
        
        Raises:
            Exception: If OpenAI API call fails
        """
        session = self.get_session(session_id)
        if not session:
            return None
        
        # Save user message
        user_msg = Message(
            session_id=session_id,
            role="user",
            content=content
        )
        self.db.add(user_msg)
        self.db.commit()
        self.logger.debug(f"Saved user message in session: {session_id}")
        
        # Build message history
        history = [
            {"role": m.role, "content": m.content}
            for m in session.messages
        ]
        
        # Get AI completion
        self.logger.info(f"Requesting completion for session: {session_id}")
        result = self.openai_service.get_completion(
            messages=history,
            model=session.model
        )
        
        # Save assistant response
        assistant_msg = Message(
            session_id=session_id,
            role="assistant",
            content=result.content,
            prompt_tokens=result.prompt_tokens,
            completion_tokens=result.completion_tokens,
            cost=result.cost
        )
        self.db.add(assistant_msg)
        self.db.commit()
        self.db.refresh(assistant_msg)
        self.db.refresh(session)
        
        self.logger.info(
            f"Saved assistant response: {result.prompt_tokens + result.completion_tokens} tokens, "
            f"cost: ${result.cost:.8f}"
        )
        
        return assistant_msg
