"""SQLAlchemy database models."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


def generate_uuid():
    """Generate a UUID string."""
    return str(uuid.uuid4())


class ChatSession(Base):
    """Represents a chat session with OpenAI."""
    
    __tablename__ = "sessions"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    title = Column(String(255), nullable=True)
    model = Column(String(50), nullable=False, default="gpt-4o-mini")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship to messages
    messages = relationship(
        "Message",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="Message.created_at"
    )
    
    @property
    def total_tokens(self) -> int:
        """Calculate total tokens used in this session."""
        return sum(
            (msg.prompt_tokens or 0) + (msg.completion_tokens or 0)
            for msg in self.messages
        )
    
    @property
    def total_cost(self) -> float:
        """Calculate total cost for this session."""
        return round(sum(msg.cost or 0 for msg in self.messages), 6)


class Message(Base):
    """Represents a single message in a chat session."""
    
    __tablename__ = "messages"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    cost = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship to session
    session = relationship("ChatSession", back_populates="messages")
