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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.Tasks)

    tasks_all = query.all()
    tasks_all = (
        [new_data.to_dict() for new_data in tasks_all] if tasks_all else tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_all": tasks_all},
    }
    return res


async def get_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.Notes)

    notes_all = query.all()
    notes_all = (
        [new_data.to_dict() for new_data in notes_all] if notes_all else notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_all": notes_all},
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


async def get_flashcards(
    request: Request,
    db: Session,
):

    query = db.query(models.Flashcards)

    flashcards_all = query.all()
    flashcards_all = (
        [new_data.to_dict() for new_data in flashcards_all]
        if flashcards_all
        else flashcards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_all": flashcards_all},
    }
    return res


async def get_subjects(
    request: Request,
    db: Session,
):

    query = db.query(models.Subjects)

    subjects_all = query.all()
    subjects_all = (
        [new_data.to_dict() for new_data in subjects_all]
        if subjects_all
        else subjects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_all": subjects_all},
    }
    return res


async def get_flashcard_decks(
    request: Request,
    db: Session,
):

    query = db.query(models.FlashcardDecks)

    flashcard_decks_all = query.all()
    flashcard_decks_all = (
        [new_data.to_dict() for new_data in flashcard_decks_all]
        if flashcard_decks_all
        else flashcard_decks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_all": flashcard_decks_all},
    }
    return res


async def get_flashcard_decks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FlashcardDecks)
    query = query.filter(and_(models.FlashcardDecks.id == id))

    flashcard_decks_one = query.first()

    flashcard_decks_one = (
        (
            flashcard_decks_one.to_dict()
            if hasattr(flashcard_decks_one, "to_dict")
            else vars(flashcard_decks_one)
        )
        if flashcard_decks_one
        else flashcard_decks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_one": flashcard_decks_one},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    weekly_goal_hours: Union[int, float] = raw_data.weekly_goal_hours
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "weekly_goal_hours": weekly_goal_hours,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def get_study_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.StudySessions)

    study_sessions_all = query.all()
    study_sessions_all = (
        [new_data.to_dict() for new_data in study_sessions_all]
        if study_sessions_all
        else study_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_all": study_sessions_all},
    }
    return res


async def get_study_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudySessions)
    query = query.filter(and_(models.StudySessions.id == id))

    study_sessions_one = query.first()

    study_sessions_one = (
        (
            study_sessions_one.to_dict()
            if hasattr(study_sessions_one, "to_dict")
            else vars(study_sessions_one)
        )
        if study_sessions_one
        else study_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_one": study_sessions_one},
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


async def get_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))

    notes_one = query.first()

    notes_one = (
        (notes_one.to_dict() if hasattr(notes_one, "to_dict") else vars(notes_one))
        if notes_one
        else notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_one": notes_one},
    }
    return res


async def get_flashcards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Flashcards)
    query = query.filter(and_(models.Flashcards.id == id))

    flashcards_one = query.first()

    flashcards_one = (
        (
            flashcards_one.to_dict()
            if hasattr(flashcards_one, "to_dict")
            else vars(flashcards_one)
        )
        if flashcards_one
        else flashcards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_one": flashcards_one},
    }
    return res


async def post_flashcards(
    request: Request,
    db: Session,
    raw_data: schemas.PostFlashcards,
):
    deck_id: Union[int, float] = raw_data.deck_id
    front_content: str = raw_data.front_content
    back_content: str = raw_data.back_content
    hint: str = raw_data.hint
    difficulty_rating: Union[int, float] = raw_data.difficulty_rating
    next_review_date_dt: str = convert_to_datetime(raw_data.next_review_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "hint": hint,
        "deck_id": deck_id,
        "back_content": back_content,
        "created_at_dt": created_at_dt,
        "front_content": front_content,
        "updated_at_dt": updated_at_dt,
        "difficulty_rating": difficulty_rating,
        "next_review_date_dt": next_review_date_dt,
    }
    new_flashcards = models.Flashcards(**record_to_be_added)
    db.add(new_flashcards)
    db.commit()
    db.refresh(new_flashcards)
    flashcards_inserted_record = new_flashcards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_inserted_record": flashcards_inserted_record},
    }
    return res


async def get_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    tasks_one = query.first()

    tasks_one = (
        (tasks_one.to_dict() if hasattr(tasks_one, "to_dict") else vars(tasks_one))
        if tasks_one
        else tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_one": tasks_one},
    }
    return res


async def get_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    subjects_one = query.first()

    subjects_one = (
        (
            subjects_one.to_dict()
            if hasattr(subjects_one, "to_dict")
            else vars(subjects_one)
        )
        if subjects_one
        else subjects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_one": subjects_one},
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


async def post_study_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudySessions,
):
    user_id: Union[int, float] = raw_data.user_id
    subject_id: Union[int, float] = raw_data.subject_id
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    session_date_dt: str = convert_to_datetime(raw_data.session_date_dt)
    pomodoros_completed: Union[int, float] = raw_data.pomodoros_completed
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "subject_id": subject_id,
        "created_at_dt": created_at_dt,
        "session_date_dt": session_date_dt,
        "duration_minutes": duration_minutes,
        "pomodoros_completed": pomodoros_completed,
    }
    new_study_sessions = models.StudySessions(**record_to_be_added)
    db.add(new_study_sessions)
    db.commit()
    db.refresh(new_study_sessions)
    study_sessions_inserted_record = new_study_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_inserted_record": study_sessions_inserted_record},
    }
    return res


async def post_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotes,
):
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    content: str = raw_data.content
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tags": tags,
        "title": title,
        "content": content,
        "subject_id": subject_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_notes = models.Notes(**record_to_be_added)
    db.add(new_notes)
    db.commit()
    db.refresh(new_notes)
    notes_inserted_record = new_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_inserted_record": notes_inserted_record},
    }
    return res


async def post_flashcard_decks(
    request: Request,
    db: Session,
    raw_data: schemas.PostFlashcardDecks,
):
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    description: str = raw_data.description
    card_count: Union[int, float] = raw_data.card_count
    last_reviewed_at_dt: str = convert_to_datetime(raw_data.last_reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "card_count": card_count,
        "subject_id": subject_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "last_reviewed_at_dt": last_reviewed_at_dt,
    }
    new_flashcard_decks = models.FlashcardDecks(**record_to_be_added)
    db.add(new_flashcard_decks)
    db.commit()
    db.refresh(new_flashcard_decks)
    flashcard_decks_inserted_record = new_flashcard_decks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_inserted_record": flashcard_decks_inserted_record},
    }
    return res


async def post_subjects(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubjects,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    color_tag: str = raw_data.color_tag
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "color_tag": color_tag,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_subjects = models.Subjects(**record_to_be_added)
    db.add(new_subjects)
    db.commit()
    db.refresh(new_subjects)
    subjects_inserted_record = new_subjects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_inserted_record": subjects_inserted_record},
    }
    return res


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    user_id: Union[int, float] = raw_data.user_id
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    priority: str = raw_data.priority
    is_completed: Union[int, float] = raw_data.is_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "priority": priority,
        "subject_id": subject_id,
        "due_date_dt": due_date_dt,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    db.refresh(new_tasks)
    tasks_inserted_record = new_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_inserted_record": tasks_inserted_record},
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


async def put_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotesId,
):
    id: str = raw_data.id
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    content: str = raw_data.content
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))
    notes_edited_record = query.first()

    if notes_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "title": title,
            "content": content,
            "subject_id": subject_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(notes_edited_record, key, value)

        db.commit()

        db.refresh(notes_edited_record)

        notes_edited_record = (
            notes_edited_record.to_dict()
            if hasattr(notes_edited_record, "to_dict")
            else vars(notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_edited_record": notes_edited_record},
    }
    return res


async def put_study_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudySessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    subject_id: Union[int, float] = raw_data.subject_id
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    session_date_dt: str = convert_to_datetime(raw_data.session_date_dt)
    pomodoros_completed: Union[int, float] = raw_data.pomodoros_completed
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StudySessions)
    query = query.filter(and_(models.StudySessions.id == id))
    study_sessions_edited_record = query.first()

    if study_sessions_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "subject_id": subject_id,
            "created_at_dt": created_at_dt,
            "session_date_dt": session_date_dt,
            "duration_minutes": duration_minutes,
            "pomodoros_completed": pomodoros_completed,
        }.items():
            setattr(study_sessions_edited_record, key, value)

        db.commit()

        db.refresh(study_sessions_edited_record)

        study_sessions_edited_record = (
            study_sessions_edited_record.to_dict()
            if hasattr(study_sessions_edited_record, "to_dict")
            else vars(study_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_edited_record": study_sessions_edited_record},
    }
    return res


async def put_flashcards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFlashcardsId,
):
    id: str = raw_data.id
    deck_id: Union[int, float] = raw_data.deck_id
    front_content: str = raw_data.front_content
    back_content: str = raw_data.back_content
    hint: str = raw_data.hint
    difficulty_rating: Union[int, float] = raw_data.difficulty_rating
    next_review_date_dt: str = convert_to_datetime(raw_data.next_review_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Flashcards)
    query = query.filter(and_(models.Flashcards.id == id))
    flashcards_edited_record = query.first()

    if flashcards_edited_record:
        for key, value in {
            "id": id,
            "hint": hint,
            "deck_id": deck_id,
            "back_content": back_content,
            "created_at_dt": created_at_dt,
            "front_content": front_content,
            "updated_at_dt": updated_at_dt,
            "difficulty_rating": difficulty_rating,
            "next_review_date_dt": next_review_date_dt,
        }.items():
            setattr(flashcards_edited_record, key, value)

        db.commit()

        db.refresh(flashcards_edited_record)

        flashcards_edited_record = (
            flashcards_edited_record.to_dict()
            if hasattr(flashcards_edited_record, "to_dict")
            else vars(flashcards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_edited_record": flashcards_edited_record},
    }
    return res


async def put_flashcard_decks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFlashcardDecksId,
):
    id: str = raw_data.id
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    description: str = raw_data.description
    card_count: Union[int, float] = raw_data.card_count
    last_reviewed_at_dt: str = convert_to_datetime(raw_data.last_reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FlashcardDecks)
    query = query.filter(and_(models.FlashcardDecks.id == id))
    flashcard_decks_edited_record = query.first()

    if flashcard_decks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "card_count": card_count,
            "subject_id": subject_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "last_reviewed_at_dt": last_reviewed_at_dt,
        }.items():
            setattr(flashcard_decks_edited_record, key, value)

        db.commit()

        db.refresh(flashcard_decks_edited_record)

        flashcard_decks_edited_record = (
            flashcard_decks_edited_record.to_dict()
            if hasattr(flashcard_decks_edited_record, "to_dict")
            else vars(flashcard_decks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_edited_record": flashcard_decks_edited_record},
    }
    return res


async def delete_flashcard_decks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FlashcardDecks)
    query = query.filter(and_(models.FlashcardDecks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        flashcard_decks_deleted = record_to_delete.to_dict()
    else:
        flashcard_decks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_deleted": flashcard_decks_deleted},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    weekly_goal_hours: Union[int, float] = raw_data.weekly_goal_hours
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "weekly_goal_hours": weekly_goal_hours,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def put_subjects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubjectsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    color_tag: str = raw_data.color_tag
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))
    subjects_edited_record = query.first()

    if subjects_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "color_tag": color_tag,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(subjects_edited_record, key, value)

        db.commit()

        db.refresh(subjects_edited_record)

        subjects_edited_record = (
            subjects_edited_record.to_dict()
            if hasattr(subjects_edited_record, "to_dict")
            else vars(subjects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_edited_record": subjects_edited_record},
    }
    return res


async def delete_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subjects_deleted = record_to_delete.to_dict()
    else:
        subjects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_deleted": subjects_deleted},
    }
    return res


async def put_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTasksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    priority: str = raw_data.priority
    is_completed: Union[int, float] = raw_data.is_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "priority": priority,
            "subject_id": subject_id,
            "due_date_dt": due_date_dt,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        db.refresh(tasks_edited_record)

        tasks_edited_record = (
            tasks_edited_record.to_dict()
            if hasattr(tasks_edited_record, "to_dict")
            else vars(tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_edited_record": tasks_edited_record},
    }
    return res


async def delete_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notes_deleted = record_to_delete.to_dict()
    else:
        notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_deleted": notes_deleted},
    }
    return res


async def delete_study_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudySessions)
    query = query.filter(and_(models.StudySessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_sessions_deleted = record_to_delete.to_dict()
    else:
        study_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_deleted": study_sessions_deleted},
    }
    return res


async def delete_flashcards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Flashcards)
    query = query.filter(and_(models.Flashcards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        flashcards_deleted = record_to_delete.to_dict()
    else:
        flashcards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_deleted": flashcards_deleted},
    }
    return res


async def delete_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tasks_deleted = record_to_delete.to_dict()
    else:
        tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_deleted": tasks_deleted},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW1AbWF5c29uLmRldiIsICJ1c2VyX2lkIjogIjY0ZTFhNTU0MTlmNzRjZTU5MmQ1Y2Y5MzBiMjllNGE1IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTIiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjY0ZTFhNTU0MTlmNzRjZTU5MmQ1Y2Y5MzBiMjllNGE1IiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg1OTMzNTkxLCAiZXhwaXJ5X3RpbWUiOiAxNzg1OTMzNTkxfSp7iYP6KLu_k8vUtNdtT4CkE8O2joQ8O9Q1czGxS0gz65NRqB4efDOn9OWkXxX8YsMGvfv00FbWFD7936huXg0",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_fb413f0924884c479753ed2c34b75a60",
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

    secret_key = """dzHiYS6_7gMn5KtfbE9ACNFy2fGjzNJ9cU3n9abSCTY="""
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

    secret_key = """dzHiYS6_7gMn5KtfbE9ACNFy2fGjzNJ9cU3n9abSCTY="""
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
            """dzHiYS6_7gMn5KtfbE9ACNFy2fGjzNJ9cU3n9abSCTY=""",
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
