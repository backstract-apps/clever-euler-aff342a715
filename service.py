from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_snippets(
    request: Request,
    db: Session,
):

    query = db.query(models.Snippets)

    snippets_all = query.all()
    snippets_all = (
        [new_data.to_dict() for new_data in snippets_all]
        if snippets_all
        else snippets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippets_all": snippets_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def get_ai_chat_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.AiChatSessions)

    ai_chat_sessions_all = query.all()
    ai_chat_sessions_all = (
        [new_data.to_dict() for new_data in ai_chat_sessions_all]
        if ai_chat_sessions_all
        else ai_chat_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_sessions_all": ai_chat_sessions_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzci5oYXJzYTIwM0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI3ZDg4ZDZjZGFmYTg0MzkxOTBlMGQyZGI1YzU3YTMzMiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJIYXJzYXZhcmRoaW5lZSBTUiIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MjIwOTcwNiwgImV4cGlyeV90aW1lIjogMTc4MjIwOTcwNn1t5a9aXs-tQzDP3C2os2bE7JbbqYGYiGj_A0sSNy0Qb5kXUcAuJ2_PeCwK2npbxuOwaDX7cetAKMBdxCZbVlEN",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_b1003c9009824d6598c9f1cd3dce3d23",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """5M6UgxiqdbMr9c88P-dW2BcGjvXrjKEE_jFFNzwK37A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_review_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.ReviewSessions)

    review_sessions_all = query.all()
    review_sessions_all = (
        [new_data.to_dict() for new_data in review_sessions_all]
        if review_sessions_all
        else review_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_sessions_all": review_sessions_all},
    }
    return res


async def get_review_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReviewSessions)
    query = query.filter(and_(models.ReviewSessions.id == id))

    review_sessions_one = query.first()

    review_sessions_one = (
        (
            review_sessions_one.to_dict()
            if hasattr(review_sessions_one, "to_dict")
            else vars(review_sessions_one)
        )
        if review_sessions_one
        else review_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_sessions_one": review_sessions_one},
    }
    return res


async def post_review_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviewSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    session_date: str = convert_to_datetime(raw_data.session_date)
    snippets_reviewed: Union[int, float] = raw_data.snippets_reviewed
    snippets_got_it: Union[int, float] = raw_data.snippets_got_it
    snippets_review_again: Union[int, float] = raw_data.snippets_review_again
    topics_covered: Union[int, float] = raw_data.topics_covered
    completed: Union[int, float] = raw_data.completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "completed": completed,
        "session_date": session_date,
        "created_at_dt": created_at_dt,
        "topics_covered": topics_covered,
        "snippets_got_it": snippets_got_it,
        "snippets_reviewed": snippets_reviewed,
        "snippets_review_again": snippets_review_again,
    }
    new_review_sessions = models.ReviewSessions(**record_to_be_added)
    db.add(new_review_sessions)
    db.commit()
    db.refresh(new_review_sessions)
    review_sessions_inserted_record = new_review_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_sessions_inserted_record": review_sessions_inserted_record},
    }
    return res


async def put_review_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_date: str = convert_to_datetime(raw_data.session_date)
    snippets_reviewed: Union[int, float] = raw_data.snippets_reviewed
    snippets_got_it: Union[int, float] = raw_data.snippets_got_it
    snippets_review_again: Union[int, float] = raw_data.snippets_review_again
    topics_covered: Union[int, float] = raw_data.topics_covered
    completed: Union[int, float] = raw_data.completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ReviewSessions)
    query = query.filter(and_(models.ReviewSessions.id == id))
    review_sessions_edited_record = query.first()

    if review_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "completed": completed,
            "session_date": session_date,
            "created_at_dt": created_at_dt,
            "topics_covered": topics_covered,
            "snippets_got_it": snippets_got_it,
            "snippets_reviewed": snippets_reviewed,
            "snippets_review_again": snippets_review_again,
        }.items():
            setattr(review_sessions_edited_record, key, value)

        db.commit()

        db.refresh(review_sessions_edited_record)

        review_sessions_edited_record = (
            review_sessions_edited_record.to_dict()
            if hasattr(review_sessions_edited_record, "to_dict")
            else vars(review_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_sessions_edited_record": review_sessions_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_quiz_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.QuizSessions)

    quiz_sessions_all = query.all()
    quiz_sessions_all = (
        [new_data.to_dict() for new_data in quiz_sessions_all]
        if quiz_sessions_all
        else quiz_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_all": quiz_sessions_all},
    }
    return res


async def get_quiz_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizSessions)
    query = query.filter(and_(models.QuizSessions.id == id))

    quiz_sessions_one = query.first()

    quiz_sessions_one = (
        (
            quiz_sessions_one.to_dict()
            if hasattr(quiz_sessions_one, "to_dict")
            else vars(quiz_sessions_one)
        )
        if quiz_sessions_one
        else quiz_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_one": quiz_sessions_one},
    }
    return res


async def post_quiz_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    topic_space_id: Union[int, float] = raw_data.topic_space_id
    snippet_id: Union[int, float] = raw_data.snippet_id
    total_questions: Union[int, float] = raw_data.total_questions
    correct_answers: Union[int, float] = raw_data.correct_answers
    completed: Union[int, float] = raw_data.completed
    score_percent: float = raw_data.score_percent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "completed": completed,
        "snippet_id": snippet_id,
        "created_at_dt": created_at_dt,
        "score_percent": score_percent,
        "topic_space_id": topic_space_id,
        "completed_at_dt": completed_at_dt,
        "correct_answers": correct_answers,
        "total_questions": total_questions,
    }
    new_quiz_sessions = models.QuizSessions(**record_to_be_added)
    db.add(new_quiz_sessions)
    db.commit()
    db.refresh(new_quiz_sessions)
    quiz_sessions_inserted_record = new_quiz_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_inserted_record": quiz_sessions_inserted_record},
    }
    return res


async def put_quiz_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    topic_space_id: Union[int, float] = raw_data.topic_space_id
    snippet_id: Union[int, float] = raw_data.snippet_id
    total_questions: Union[int, float] = raw_data.total_questions
    correct_answers: Union[int, float] = raw_data.correct_answers
    completed: Union[int, float] = raw_data.completed
    score_percent: float = raw_data.score_percent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.QuizSessions)
    query = query.filter(and_(models.QuizSessions.id == id))
    quiz_sessions_edited_record = query.first()

    if quiz_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "completed": completed,
            "snippet_id": snippet_id,
            "created_at_dt": created_at_dt,
            "score_percent": score_percent,
            "topic_space_id": topic_space_id,
            "completed_at_dt": completed_at_dt,
            "correct_answers": correct_answers,
            "total_questions": total_questions,
        }.items():
            setattr(quiz_sessions_edited_record, key, value)

        db.commit()

        db.refresh(quiz_sessions_edited_record)

        quiz_sessions_edited_record = (
            quiz_sessions_edited_record.to_dict()
            if hasattr(quiz_sessions_edited_record, "to_dict")
            else vars(quiz_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_edited_record": quiz_sessions_edited_record},
    }
    return res


async def get_topic_spaces(
    request: Request,
    db: Session,
):

    query = db.query(models.TopicSpaces)

    topic_spaces_all = query.all()
    topic_spaces_all = (
        [new_data.to_dict() for new_data in topic_spaces_all]
        if topic_spaces_all
        else topic_spaces_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_spaces_all": topic_spaces_all},
    }
    return res


async def get_ai_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.AiChatMessages)

    ai_chat_messages_all = query.all()
    ai_chat_messages_all = (
        [new_data.to_dict() for new_data in ai_chat_messages_all]
        if ai_chat_messages_all
        else ai_chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_messages_all": ai_chat_messages_all},
    }
    return res


async def get_ai_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiChatMessages)
    query = query.filter(and_(models.AiChatMessages.id == id))

    ai_chat_messages_one = query.first()

    ai_chat_messages_one = (
        (
            ai_chat_messages_one.to_dict()
            if hasattr(ai_chat_messages_one, "to_dict")
            else vars(ai_chat_messages_one)
        )
        if ai_chat_messages_one
        else ai_chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_messages_one": ai_chat_messages_one},
    }
    return res


async def post_ai_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiChatMessages,
):
    ai_chat_session_id: Union[int, float] = raw_data.ai_chat_session_id
    role: str = raw_data.role
    content: str = raw_data.content
    message_type: str = raw_data.message_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "content": content,
        "message_type": message_type,
        "created_at_dt": created_at_dt,
        "ai_chat_session_id": ai_chat_session_id,
    }
    new_ai_chat_messages = models.AiChatMessages(**record_to_be_added)
    db.add(new_ai_chat_messages)
    db.commit()
    db.refresh(new_ai_chat_messages)
    ai_chat_messages_inserted_record = new_ai_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_messages_inserted_record": ai_chat_messages_inserted_record},
    }
    return res


async def put_ai_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiChatMessagesId,
):
    id: str = raw_data.id
    ai_chat_session_id: Union[int, float] = raw_data.ai_chat_session_id
    role: str = raw_data.role
    content: str = raw_data.content
    message_type: str = raw_data.message_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AiChatMessages)
    query = query.filter(and_(models.AiChatMessages.id == id))
    ai_chat_messages_edited_record = query.first()

    if ai_chat_messages_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "content": content,
            "message_type": message_type,
            "created_at_dt": created_at_dt,
            "ai_chat_session_id": ai_chat_session_id,
        }.items():
            setattr(ai_chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(ai_chat_messages_edited_record)

        ai_chat_messages_edited_record = (
            ai_chat_messages_edited_record.to_dict()
            if hasattr(ai_chat_messages_edited_record, "to_dict")
            else vars(ai_chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_messages_edited_record": ai_chat_messages_edited_record},
    }
    return res


async def delete_ai_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiChatMessages)
    query = query.filter(and_(models.AiChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_chat_messages_deleted = record_to_delete.to_dict()
    else:
        ai_chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_messages_deleted": ai_chat_messages_deleted},
    }
    return res


async def get_quiz_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.QuizQuestions)

    quiz_questions_all = query.all()
    quiz_questions_all = (
        [new_data.to_dict() for new_data in quiz_questions_all]
        if quiz_questions_all
        else quiz_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_all": quiz_questions_all},
    }
    return res


async def get_quiz_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizQuestions)
    query = query.filter(and_(models.QuizQuestions.id == id))

    quiz_questions_one = query.first()

    quiz_questions_one = (
        (
            quiz_questions_one.to_dict()
            if hasattr(quiz_questions_one, "to_dict")
            else vars(quiz_questions_one)
        )
        if quiz_questions_one
        else quiz_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_one": quiz_questions_one},
    }
    return res


async def post_quiz_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizQuestions,
):
    quiz_session_id: Union[int, float] = raw_data.quiz_session_id
    snippet_id: Union[int, float] = raw_data.snippet_id
    question_type: str = raw_data.question_type
    question_text: str = raw_data.question_text
    option_a: str = raw_data.option_a
    option_b: str = raw_data.option_b
    option_c: str = raw_data.option_c
    option_d: str = raw_data.option_d
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    user_answer: str = raw_data.user_answer
    is_correct: Union[int, float] = raw_data.is_correct
    answered_at_dt: str = convert_to_datetime(raw_data.answered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "option_a": option_a,
        "option_b": option_b,
        "option_c": option_c,
        "option_d": option_d,
        "is_correct": is_correct,
        "snippet_id": snippet_id,
        "explanation": explanation,
        "user_answer": user_answer,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "question_type": question_type,
        "answered_at_dt": answered_at_dt,
        "correct_answer": correct_answer,
        "quiz_session_id": quiz_session_id,
    }
    new_quiz_questions = models.QuizQuestions(**record_to_be_added)
    db.add(new_quiz_questions)
    db.commit()
    db.refresh(new_quiz_questions)
    quiz_questions_inserted_record = new_quiz_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_inserted_record": quiz_questions_inserted_record},
    }
    return res


async def put_quiz_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizQuestionsId,
):
    id: str = raw_data.id
    quiz_session_id: Union[int, float] = raw_data.quiz_session_id
    snippet_id: Union[int, float] = raw_data.snippet_id
    question_type: str = raw_data.question_type
    question_text: str = raw_data.question_text
    option_a: str = raw_data.option_a
    option_b: str = raw_data.option_b
    option_c: str = raw_data.option_c
    option_d: str = raw_data.option_d
    correct_answer: str = raw_data.correct_answer
    explanation: str = raw_data.explanation
    user_answer: str = raw_data.user_answer
    is_correct: Union[int, float] = raw_data.is_correct
    answered_at_dt: str = convert_to_datetime(raw_data.answered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.QuizQuestions)
    query = query.filter(and_(models.QuizQuestions.id == id))
    quiz_questions_edited_record = query.first()

    if quiz_questions_edited_record:
        for key, value in {
            "id": id,
            "option_a": option_a,
            "option_b": option_b,
            "option_c": option_c,
            "option_d": option_d,
            "is_correct": is_correct,
            "snippet_id": snippet_id,
            "explanation": explanation,
            "user_answer": user_answer,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "question_type": question_type,
            "answered_at_dt": answered_at_dt,
            "correct_answer": correct_answer,
            "quiz_session_id": quiz_session_id,
        }.items():
            setattr(quiz_questions_edited_record, key, value)

        db.commit()

        db.refresh(quiz_questions_edited_record)

        quiz_questions_edited_record = (
            quiz_questions_edited_record.to_dict()
            if hasattr(quiz_questions_edited_record, "to_dict")
            else vars(quiz_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_edited_record": quiz_questions_edited_record},
    }
    return res


async def get_snippet_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.SnippetTags)

    snippet_tags_all = query.all()
    snippet_tags_all = (
        [new_data.to_dict() for new_data in snippet_tags_all]
        if snippet_tags_all
        else snippet_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippet_tags_all": snippet_tags_all},
    }
    return res


async def delete_quiz_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizSessions)
    query = query.filter(and_(models.QuizSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quiz_sessions_deleted = record_to_delete.to_dict()
    else:
        quiz_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_deleted": quiz_sessions_deleted},
    }
    return res


async def delete_review_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReviewSessions)
    query = query.filter(and_(models.ReviewSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        review_sessions_deleted = record_to_delete.to_dict()
    else:
        review_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_sessions_deleted": review_sessions_deleted},
    }
    return res


async def delete_quiz_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizQuestions)
    query = query.filter(and_(models.QuizQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quiz_questions_deleted = record_to_delete.to_dict()
    else:
        quiz_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_questions_deleted": quiz_questions_deleted},
    }
    return res


async def get_review_session_items(
    request: Request,
    db: Session,
):

    query = db.query(models.ReviewSessionItems)

    review_session_items_all = query.all()
    review_session_items_all = (
        [new_data.to_dict() for new_data in review_session_items_all]
        if review_session_items_all
        else review_session_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_session_items_all": review_session_items_all},
    }
    return res


async def get_review_session_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReviewSessionItems)
    query = query.filter(and_(models.ReviewSessionItems.id == id))

    review_session_items_one = query.first()

    review_session_items_one = (
        (
            review_session_items_one.to_dict()
            if hasattr(review_session_items_one, "to_dict")
            else vars(review_session_items_one)
        )
        if review_session_items_one
        else review_session_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_session_items_one": review_session_items_one},
    }
    return res


async def post_review_session_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviewSessionItems,
):
    review_session_id: Union[int, float] = raw_data.review_session_id
    snippet_id: Union[int, float] = raw_data.snippet_id
    action: str = raw_data.action
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    record_to_be_added = {
        "action": action,
        "snippet_id": snippet_id,
        "reviewed_at_dt": reviewed_at_dt,
        "review_session_id": review_session_id,
    }
    new_review_session_items = models.ReviewSessionItems(**record_to_be_added)
    db.add(new_review_session_items)
    db.commit()
    db.refresh(new_review_session_items)
    review_session_items_inserted_record = new_review_session_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "review_session_items_inserted_record": review_session_items_inserted_record
        },
    }
    return res


async def put_review_session_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewSessionItemsId,
):
    id: str = raw_data.id
    review_session_id: Union[int, float] = raw_data.review_session_id
    snippet_id: Union[int, float] = raw_data.snippet_id
    action: str = raw_data.action
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    query = db.query(models.ReviewSessionItems)
    query = query.filter(and_(models.ReviewSessionItems.id == id))
    review_session_items_edited_record = query.first()

    if review_session_items_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "snippet_id": snippet_id,
            "reviewed_at_dt": reviewed_at_dt,
            "review_session_id": review_session_id,
        }.items():
            setattr(review_session_items_edited_record, key, value)

        db.commit()

        db.refresh(review_session_items_edited_record)

        review_session_items_edited_record = (
            review_session_items_edited_record.to_dict()
            if hasattr(review_session_items_edited_record, "to_dict")
            else vars(review_session_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "review_session_items_edited_record": review_session_items_edited_record
        },
    }
    return res


async def delete_review_session_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReviewSessionItems)
    query = query.filter(and_(models.ReviewSessionItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        review_session_items_deleted = record_to_delete.to_dict()
    else:
        review_session_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_session_items_deleted": review_session_items_deleted},
    }
    return res


async def get_topic_spaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TopicSpaces)
    query = query.filter(and_(models.TopicSpaces.id == id))

    topic_spaces_one = query.first()

    topic_spaces_one = (
        (
            topic_spaces_one.to_dict()
            if hasattr(topic_spaces_one, "to_dict")
            else vars(topic_spaces_one)
        )
        if topic_spaces_one
        else topic_spaces_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_spaces_one": topic_spaces_one},
    }
    return res


async def post_topic_spaces(
    request: Request,
    db: Session,
    raw_data: schemas.PostTopicSpaces,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color_tag: str = raw_data.color_tag
    description: str = raw_data.description
    snippet_count: Union[int, float] = raw_data.snippet_count
    last_reviewed_dt: str = convert_to_datetime(raw_data.last_reviewed_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "color_tag": color_tag,
        "description": description,
        "created_at_dt": created_at_dt,
        "snippet_count": snippet_count,
        "updated_at_dt": updated_at_dt,
        "last_reviewed_dt": last_reviewed_dt,
    }
    new_topic_spaces = models.TopicSpaces(**record_to_be_added)
    db.add(new_topic_spaces)
    db.commit()
    db.refresh(new_topic_spaces)
    topic_spaces_inserted_record = new_topic_spaces.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_spaces_inserted_record": topic_spaces_inserted_record},
    }
    return res


async def put_topic_spaces_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTopicSpacesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color_tag: str = raw_data.color_tag
    description: str = raw_data.description
    snippet_count: Union[int, float] = raw_data.snippet_count
    last_reviewed_dt: str = convert_to_datetime(raw_data.last_reviewed_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.TopicSpaces)
    query = query.filter(and_(models.TopicSpaces.id == id))
    topic_spaces_edited_record = query.first()

    if topic_spaces_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "color_tag": color_tag,
            "description": description,
            "created_at_dt": created_at_dt,
            "snippet_count": snippet_count,
            "updated_at_dt": updated_at_dt,
            "last_reviewed_dt": last_reviewed_dt,
        }.items():
            setattr(topic_spaces_edited_record, key, value)

        db.commit()

        db.refresh(topic_spaces_edited_record)

        topic_spaces_edited_record = (
            topic_spaces_edited_record.to_dict()
            if hasattr(topic_spaces_edited_record, "to_dict")
            else vars(topic_spaces_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_spaces_edited_record": topic_spaces_edited_record},
    }
    return res


async def delete_topic_spaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TopicSpaces)
    query = query.filter(and_(models.TopicSpaces.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        topic_spaces_deleted = record_to_delete.to_dict()
    else:
        topic_spaces_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topic_spaces_deleted": topic_spaces_deleted},
    }
    return res


async def get_ai_chat_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiChatSessions)
    query = query.filter(and_(models.AiChatSessions.id == id))

    ai_chat_sessions_one = query.first()

    ai_chat_sessions_one = (
        (
            ai_chat_sessions_one.to_dict()
            if hasattr(ai_chat_sessions_one, "to_dict")
            else vars(ai_chat_sessions_one)
        )
        if ai_chat_sessions_one
        else ai_chat_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_sessions_one": ai_chat_sessions_one},
    }
    return res


async def post_ai_chat_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiChatSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    context_type: str = raw_data.context_type
    context_ref_id: Union[int, float] = raw_data.context_ref_id
    context_ref_type: str = raw_data.context_ref_type
    title: str = raw_data.title
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "context_type": context_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "context_ref_id": context_ref_id,
        "context_ref_type": context_ref_type,
    }
    new_ai_chat_sessions = models.AiChatSessions(**record_to_be_added)
    db.add(new_ai_chat_sessions)
    db.commit()
    db.refresh(new_ai_chat_sessions)
    ai_chat_sessions_inserted_record = new_ai_chat_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_sessions_inserted_record": ai_chat_sessions_inserted_record},
    }
    return res


async def put_ai_chat_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiChatSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    context_type: str = raw_data.context_type
    context_ref_id: Union[int, float] = raw_data.context_ref_id
    context_ref_type: str = raw_data.context_ref_type
    title: str = raw_data.title
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AiChatSessions)
    query = query.filter(and_(models.AiChatSessions.id == id))
    ai_chat_sessions_edited_record = query.first()

    if ai_chat_sessions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "context_type": context_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "context_ref_id": context_ref_id,
            "context_ref_type": context_ref_type,
        }.items():
            setattr(ai_chat_sessions_edited_record, key, value)

        db.commit()

        db.refresh(ai_chat_sessions_edited_record)

        ai_chat_sessions_edited_record = (
            ai_chat_sessions_edited_record.to_dict()
            if hasattr(ai_chat_sessions_edited_record, "to_dict")
            else vars(ai_chat_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_sessions_edited_record": ai_chat_sessions_edited_record},
    }
    return res


async def delete_ai_chat_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiChatSessions)
    query = query.filter(and_(models.AiChatSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_chat_sessions_deleted = record_to_delete.to_dict()
    else:
        ai_chat_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_chat_sessions_deleted": ai_chat_sessions_deleted},
    }
    return res


async def get_snippets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Snippets)
    query = query.filter(and_(models.Snippets.id == id))

    snippets_one = query.first()

    snippets_one = (
        (
            snippets_one.to_dict()
            if hasattr(snippets_one, "to_dict")
            else vars(snippets_one)
        )
        if snippets_one
        else snippets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippets_one": snippets_one},
    }
    return res


async def post_snippets(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnippets,
):
    topic_space_id: Union[int, float] = raw_data.topic_space_id
    title: str = raw_data.title
    code_content: str = raw_data.code_content
    language: str = raw_data.language
    personal_notes: str = raw_data.personal_notes
    difficulty: str = raw_data.difficulty
    review_status: str = raw_data.review_status
    next_review_date: str = convert_to_datetime(raw_data.next_review_date)
    review_interval_days: Union[int, float] = raw_data.review_interval_days
    times_reviewed: Union[int, float] = raw_data.times_reviewed
    times_got_it: Union[int, float] = raw_data.times_got_it
    ai_summary: str = raw_data.ai_summary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "language": language,
        "ai_summary": ai_summary,
        "difficulty": difficulty,
        "code_content": code_content,
        "times_got_it": times_got_it,
        "created_at_dt": created_at_dt,
        "review_status": review_status,
        "updated_at_dt": updated_at_dt,
        "personal_notes": personal_notes,
        "times_reviewed": times_reviewed,
        "topic_space_id": topic_space_id,
        "next_review_date": next_review_date,
        "review_interval_days": review_interval_days,
    }
    new_snippets = models.Snippets(**record_to_be_added)
    db.add(new_snippets)
    db.commit()
    db.refresh(new_snippets)
    snippets_inserted_record = new_snippets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippets_inserted_record": snippets_inserted_record},
    }
    return res


async def put_snippets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnippetsId,
):
    id: str = raw_data.id
    topic_space_id: Union[int, float] = raw_data.topic_space_id
    title: str = raw_data.title
    code_content: str = raw_data.code_content
    language: str = raw_data.language
    personal_notes: str = raw_data.personal_notes
    difficulty: str = raw_data.difficulty
    review_status: str = raw_data.review_status
    next_review_date: str = convert_to_datetime(raw_data.next_review_date)
    review_interval_days: Union[int, float] = raw_data.review_interval_days
    times_reviewed: Union[int, float] = raw_data.times_reviewed
    times_got_it: Union[int, float] = raw_data.times_got_it
    ai_summary: str = raw_data.ai_summary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Snippets)
    query = query.filter(and_(models.Snippets.id == id))
    snippets_edited_record = query.first()

    if snippets_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "language": language,
            "ai_summary": ai_summary,
            "difficulty": difficulty,
            "code_content": code_content,
            "times_got_it": times_got_it,
            "created_at_dt": created_at_dt,
            "review_status": review_status,
            "updated_at_dt": updated_at_dt,
            "personal_notes": personal_notes,
            "times_reviewed": times_reviewed,
            "topic_space_id": topic_space_id,
            "next_review_date": next_review_date,
            "review_interval_days": review_interval_days,
        }.items():
            setattr(snippets_edited_record, key, value)

        db.commit()

        db.refresh(snippets_edited_record)

        snippets_edited_record = (
            snippets_edited_record.to_dict()
            if hasattr(snippets_edited_record, "to_dict")
            else vars(snippets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippets_edited_record": snippets_edited_record},
    }
    return res


async def delete_snippets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Snippets)
    query = query.filter(and_(models.Snippets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snippets_deleted = record_to_delete.to_dict()
    else:
        snippets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippets_deleted": snippets_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """5M6UgxiqdbMr9c88P-dW2BcGjvXrjKEE_jFFNzwK37A="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    streak_count: Union[int, float] = raw_data.streak_count
    last_review_date: str = convert_to_datetime(raw_data.last_review_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "display_name": display_name,
        "streak_count": streak_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "last_review_date": last_review_date,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    streak_count: Union[int, float] = raw_data.streak_count
    last_review_date: str = convert_to_datetime(raw_data.last_review_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "display_name": display_name,
            "streak_count": streak_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "last_review_date": last_review_date,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_snippet_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnippetTags)
    query = query.filter(and_(models.SnippetTags.id == id))

    snippet_tags_one = query.first()

    snippet_tags_one = (
        (
            snippet_tags_one.to_dict()
            if hasattr(snippet_tags_one, "to_dict")
            else vars(snippet_tags_one)
        )
        if snippet_tags_one
        else snippet_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippet_tags_one": snippet_tags_one},
    }
    return res


async def post_snippet_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnippetTags,
):
    snippet_id: Union[int, float] = raw_data.snippet_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tag_name": tag_name,
        "snippet_id": snippet_id,
        "created_at_dt": created_at_dt,
    }
    new_snippet_tags = models.SnippetTags(**record_to_be_added)
    db.add(new_snippet_tags)
    db.commit()
    db.refresh(new_snippet_tags)
    snippet_tags_inserted_record = new_snippet_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippet_tags_inserted_record": snippet_tags_inserted_record},
    }
    return res


async def put_snippet_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnippetTagsId,
):
    id: str = raw_data.id
    snippet_id: Union[int, float] = raw_data.snippet_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SnippetTags)
    query = query.filter(and_(models.SnippetTags.id == id))
    snippet_tags_edited_record = query.first()

    if snippet_tags_edited_record:
        for key, value in {
            "id": id,
            "tag_name": tag_name,
            "snippet_id": snippet_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(snippet_tags_edited_record, key, value)

        db.commit()

        db.refresh(snippet_tags_edited_record)

        snippet_tags_edited_record = (
            snippet_tags_edited_record.to_dict()
            if hasattr(snippet_tags_edited_record, "to_dict")
            else vars(snippet_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippet_tags_edited_record": snippet_tags_edited_record},
    }
    return res


async def delete_snippet_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnippetTags)
    query = query.filter(and_(models.SnippetTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snippet_tags_deleted = record_to_delete.to_dict()
    else:
        snippet_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snippet_tags_deleted": snippet_tags_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """5M6UgxiqdbMr9c88P-dW2BcGjvXrjKEE_jFFNzwK37A=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
