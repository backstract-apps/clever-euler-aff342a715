from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AiChatMessages(Base):
    __tablename__ = "ai_chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ai_chat_session_id = Column(Integer)
    role = Column(String)
    content = Column(String)
    message_type = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AiChatSessions(Base):
    __tablename__ = "ai_chat_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    context_type = Column(String)
    context_ref_id = Column(Integer, nullable=True)
    context_ref_type = Column(String, nullable=True)
    title = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String)
    streak_count = Column(Integer)
    last_review_date = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuizQuestions(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quiz_session_id = Column(Integer)
    snippet_id = Column(Integer, nullable=True)
    question_type = Column(String)
    question_text = Column(String)
    option_a = Column(String, nullable=True)
    option_b = Column(String, nullable=True)
    option_c = Column(String, nullable=True)
    option_d = Column(String, nullable=True)
    correct_answer = Column(String)
    explanation = Column(String, nullable=True)
    user_answer = Column(String, nullable=True)
    is_correct = Column(Integer, nullable=True)
    answered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuizSessions(Base):
    __tablename__ = "quiz_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    topic_space_id = Column(Integer, nullable=True)
    snippet_id = Column(Integer, nullable=True)
    total_questions = Column(Integer)
    correct_answers = Column(Integer)
    completed = Column(Integer)
    score_percent = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ReviewSessionItems(Base):
    __tablename__ = "review_session_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    review_session_id = Column(Integer)
    snippet_id = Column(Integer)
    action = Column(String)
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ReviewSessions(Base):
    __tablename__ = "review_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    session_date = Column(String)
    snippets_reviewed = Column(Integer)
    snippets_got_it = Column(Integer)
    snippets_review_again = Column(Integer)
    topics_covered = Column(Integer)
    completed = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SnippetTags(Base):
    __tablename__ = "snippet_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    snippet_id = Column(Integer)
    tag_name = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Snippets(Base):
    __tablename__ = "snippets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    topic_space_id = Column(Integer)
    title = Column(String)
    code_content = Column(String)
    language = Column(String)
    personal_notes = Column(String, nullable=True)
    difficulty = Column(String)
    review_status = Column(String)
    next_review_date = Column(String, nullable=True)
    review_interval_days = Column(Integer)
    times_reviewed = Column(Integer)
    times_got_it = Column(Integer)
    ai_summary = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TopicSpaces(Base):
    __tablename__ = "topic_spaces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    color_tag = Column(String)
    description = Column(String, nullable=True)
    snippet_count = Column(Integer)
    last_reviewed_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


