from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AiChatMessages(BaseModel):
    ai_chat_session_id: int
    role: str
    content: str
    message_type: str
    created_at_dt: Optional[Any]=None


class ReadAiChatMessages(BaseModel):
    ai_chat_session_id: int
    role: str
    content: str
    message_type: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AiChatSessions(BaseModel):
    user_id: int
    context_type: str
    context_ref_id: Optional[Union[int, float]]=None
    context_ref_type: Optional[str]=None
    title: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAiChatSessions(BaseModel):
    user_id: int
    context_type: str
    context_ref_id: Optional[Union[int, float]]=None
    context_ref_type: Optional[str]=None
    title: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: str
    streak_count: int
    last_review_date: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: str
    streak_count: int
    last_review_date: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuizQuestions(BaseModel):
    quiz_session_id: int
    snippet_id: Optional[Union[int, float]]=None
    question_type: str
    question_text: str
    option_a: Optional[str]=None
    option_b: Optional[str]=None
    option_c: Optional[str]=None
    option_d: Optional[str]=None
    correct_answer: str
    explanation: Optional[str]=None
    user_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    answered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadQuizQuestions(BaseModel):
    quiz_session_id: int
    snippet_id: Optional[Union[int, float]]=None
    question_type: str
    question_text: str
    option_a: Optional[str]=None
    option_b: Optional[str]=None
    option_c: Optional[str]=None
    option_d: Optional[str]=None
    correct_answer: str
    explanation: Optional[str]=None
    user_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    answered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuizSessions(BaseModel):
    user_id: int
    topic_space_id: Optional[Union[int, float]]=None
    snippet_id: Optional[Union[int, float]]=None
    total_questions: int
    correct_answers: int
    completed: int
    score_percent: Optional[float]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadQuizSessions(BaseModel):
    user_id: int
    topic_space_id: Optional[Union[int, float]]=None
    snippet_id: Optional[Union[int, float]]=None
    total_questions: int
    correct_answers: int
    completed: int
    score_percent: Optional[float]=None
    created_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReviewSessionItems(BaseModel):
    review_session_id: int
    snippet_id: int
    action: str
    reviewed_at_dt: Optional[Any]=None


class ReadReviewSessionItems(BaseModel):
    review_session_id: int
    snippet_id: int
    action: str
    reviewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReviewSessions(BaseModel):
    user_id: int
    session_date: str
    snippets_reviewed: int
    snippets_got_it: int
    snippets_review_again: int
    topics_covered: int
    completed: int
    created_at_dt: Optional[Any]=None


class ReadReviewSessions(BaseModel):
    user_id: int
    session_date: str
    snippets_reviewed: int
    snippets_got_it: int
    snippets_review_again: int
    topics_covered: int
    completed: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SnippetTags(BaseModel):
    snippet_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None


class ReadSnippetTags(BaseModel):
    snippet_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Snippets(BaseModel):
    topic_space_id: int
    title: str
    code_content: str
    language: str
    personal_notes: Optional[str]=None
    difficulty: str
    review_status: str
    next_review_date: Optional[str]=None
    review_interval_days: int
    times_reviewed: int
    times_got_it: int
    ai_summary: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSnippets(BaseModel):
    topic_space_id: int
    title: str
    code_content: str
    language: str
    personal_notes: Optional[str]=None
    difficulty: str
    review_status: str
    next_review_date: Optional[str]=None
    review_interval_days: int
    times_reviewed: int
    times_got_it: int
    ai_summary: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TopicSpaces(BaseModel):
    user_id: int
    name: str
    color_tag: str
    description: Optional[str]=None
    snippet_count: int
    last_reviewed_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTopicSpaces(BaseModel):
    user_id: int
    name: str
    color_tag: str
    description: Optional[str]=None
    snippet_count: int
    last_reviewed_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostReviewSessions(BaseModel):
    user_id: int = Field(...)
    session_date: str = Field(..., max_length=100)
    snippets_reviewed: int = Field(...)
    snippets_got_it: int = Field(...)
    snippets_review_again: int = Field(...)
    topics_covered: int = Field(...)
    completed: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    session_date: str = Field(..., max_length=100)
    snippets_reviewed: int = Field(...)
    snippets_got_it: int = Field(...)
    snippets_review_again: int = Field(...)
    topics_covered: int = Field(...)
    completed: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    topic_space_id: Optional[Union[int, float]]=None
    snippet_id: Optional[Union[int, float]]=None
    total_questions: Union[int, float] = Field(...)
    correct_answers: Union[int, float] = Field(...)
    completed: Union[int, float] = Field(...)
    score_percent: Optional[Any]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    topic_space_id: Optional[Union[int, float]]=None
    snippet_id: Optional[Union[int, float]]=None
    total_questions: Union[int, float] = Field(...)
    correct_answers: Union[int, float] = Field(...)
    completed: Union[int, float] = Field(...)
    score_percent: Optional[Any]=None
    created_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAiChatMessages(BaseModel):
    ai_chat_session_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    content: str = Field(..., max_length=100)
    message_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    ai_chat_session_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    content: str = Field(..., max_length=100)
    message_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizQuestions(BaseModel):
    quiz_session_id: Union[int, float] = Field(...)
    snippet_id: Optional[Union[int, float]]=None
    question_type: str = Field(..., max_length=30)
    question_text: str = Field(..., max_length=100)
    option_a: Optional[str]=None
    option_b: Optional[str]=None
    option_c: Optional[str]=None
    option_d: Optional[str]=None
    correct_answer: str = Field(..., max_length=100)
    explanation: Optional[str]=None
    user_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    answered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    quiz_session_id: Union[int, float] = Field(...)
    snippet_id: Optional[Union[int, float]]=None
    question_type: str = Field(..., max_length=30)
    question_text: str = Field(..., max_length=100)
    option_a: Optional[str]=None
    option_b: Optional[str]=None
    option_c: Optional[str]=None
    option_d: Optional[str]=None
    correct_answer: str = Field(..., max_length=100)
    explanation: Optional[str]=None
    user_answer: Optional[str]=None
    is_correct: Optional[Union[int, float]]=None
    answered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviewSessionItems(BaseModel):
    review_session_id: Union[int, float] = Field(...)
    snippet_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=20)
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewSessionItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    review_session_id: Union[int, float] = Field(...)
    snippet_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=20)
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTopicSpaces(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    color_tag: str = Field(..., max_length=10)
    description: Optional[str]=None
    snippet_count: Union[int, float] = Field(...)
    last_reviewed_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTopicSpacesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    color_tag: str = Field(..., max_length=10)
    description: Optional[str]=None
    snippet_count: Union[int, float] = Field(...)
    last_reviewed_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAiChatSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    context_type: str = Field(..., max_length=30)
    context_ref_id: Optional[Union[int, float]]=None
    context_ref_type: Optional[str]=None
    title: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiChatSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    context_type: str = Field(..., max_length=30)
    context_ref_id: Optional[Union[int, float]]=None
    context_ref_type: Optional[str]=None
    title: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnippets(BaseModel):
    topic_space_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    code_content: str = Field(..., max_length=100)
    language: str = Field(..., max_length=50)
    personal_notes: Optional[str]=None
    difficulty: str = Field(..., max_length=20)
    review_status: str = Field(..., max_length=20)
    next_review_date: Optional[str]=None
    review_interval_days: Union[int, float] = Field(...)
    times_reviewed: Union[int, float] = Field(...)
    times_got_it: Union[int, float] = Field(...)
    ai_summary: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSnippetsId(BaseModel):
    id: str = Field(..., max_length=100)
    topic_space_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    code_content: str = Field(..., max_length=100)
    language: str = Field(..., max_length=50)
    personal_notes: Optional[str]=None
    difficulty: str = Field(..., max_length=20)
    review_status: str = Field(..., max_length=20)
    next_review_date: Optional[str]=None
    review_interval_days: Union[int, float] = Field(...)
    times_reviewed: Union[int, float] = Field(...)
    times_got_it: Union[int, float] = Field(...)
    ai_summary: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    streak_count: Union[int, float] = Field(...)
    last_review_date: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    streak_count: Union[int, float] = Field(...)
    last_review_date: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnippetTags(BaseModel):
    snippet_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSnippetTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    snippet_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_review_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_quiz_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_quiz_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quiz_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_review_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quiz_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewSessionItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_review_session_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewSessionItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_review_session_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTopicSpacesIdQueryParams(BaseModel):
    """Query parameter validation for get_topic_spaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTopicSpacesIdQueryParams(BaseModel):
    """Query parameter validation for delete_topic_spaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiChatSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_chat_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiChatSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_chat_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnippetsIdQueryParams(BaseModel):
    """Query parameter validation for get_snippets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnippetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_snippets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnippetTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_snippet_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnippetTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_snippet_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
