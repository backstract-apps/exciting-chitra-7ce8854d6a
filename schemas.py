from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class FlashcardDecks(BaseModel):
    subject_id: int
    title: str
    description: Optional[str]=None
    card_count: Optional[Union[int, float]]=None
    last_reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFlashcardDecks(BaseModel):
    subject_id: int
    title: str
    description: Optional[str]=None
    card_count: Optional[Union[int, float]]=None
    last_reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Flashcards(BaseModel):
    deck_id: int
    front_content: str
    back_content: str
    hint: Optional[str]=None
    difficulty_rating: Optional[Union[int, float]]=None
    next_review_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFlashcards(BaseModel):
    deck_id: int
    front_content: str
    back_content: str
    hint: Optional[str]=None
    difficulty_rating: Optional[Union[int, float]]=None
    next_review_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notes(BaseModel):
    subject_id: int
    title: str
    content: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNotes(BaseModel):
    subject_id: int
    title: str
    content: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudySessions(BaseModel):
    user_id: int
    subject_id: Optional[Union[int, float]]=None
    duration_minutes: int
    session_date_dt: Optional[Any]=None
    pomodoros_completed: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStudySessions(BaseModel):
    user_id: int
    subject_id: Optional[Union[int, float]]=None
    duration_minutes: int
    session_date_dt: Optional[Any]=None
    pomodoros_completed: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subjects(BaseModel):
    user_id: int
    title: str
    color_tag: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSubjects(BaseModel):
    user_id: int
    title: str
    color_tag: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tasks(BaseModel):
    user_id: int
    subject_id: Optional[Union[int, float]]=None
    title: str
    due_date_dt: Optional[Any]=None
    priority: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTasks(BaseModel):
    user_id: int
    subject_id: Optional[Union[int, float]]=None
    title: str
    due_date_dt: Optional[Any]=None
    priority: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    weekly_goal_hours: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    weekly_goal_hours: Optional[Union[int, float]]=None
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




class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    weekly_goal_hours: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFlashcards(BaseModel):
    deck_id: Union[int, float] = Field(...)
    front_content: str = Field(..., max_length=100)
    back_content: str = Field(..., max_length=100)
    hint: Optional[str]=None
    difficulty_rating: Optional[Union[int, float]]=None
    next_review_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



class PostStudySessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    subject_id: Optional[Union[int, float]]=None
    duration_minutes: Union[int, float] = Field(...)
    session_date_dt: Optional[str]=None
    pomodoros_completed: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotes(BaseModel):
    subject_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    content: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFlashcardDecks(BaseModel):
    subject_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    card_count: Optional[Union[int, float]]=None
    last_reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubjects(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    color_tag: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTasks(BaseModel):
    user_id: Union[int, float] = Field(...)
    subject_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    due_date_dt: Optional[str]=None
    priority: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    subject_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    content: Optional[str]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudySessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    subject_id: Optional[Union[int, float]]=None
    duration_minutes: Union[int, float] = Field(...)
    session_date_dt: Optional[str]=None
    pomodoros_completed: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFlashcardsId(BaseModel):
    id: str = Field(..., max_length=100)
    deck_id: Union[int, float] = Field(...)
    front_content: str = Field(..., max_length=100)
    back_content: str = Field(..., max_length=100)
    hint: Optional[str]=None
    difficulty_rating: Optional[Union[int, float]]=None
    next_review_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFlashcardDecksId(BaseModel):
    id: str = Field(..., max_length=100)
    subject_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    card_count: Optional[Union[int, float]]=None
    last_reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    weekly_goal_hours: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    color_tag: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    subject_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    due_date_dt: Optional[str]=None
    priority: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



# Query Parameter Validation Schemas

class GetFlashcardDecksIdQueryParams(BaseModel):
    """Query parameter validation for get_flashcard_decks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudySessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_study_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFlashcardsIdQueryParams(BaseModel):
    """Query parameter validation for get_flashcards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFlashcardDecksIdQueryParams(BaseModel):
    """Query parameter validation for delete_flashcard_decks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudySessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFlashcardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_flashcards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
