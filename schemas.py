from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class LeaderboardSnapshots(BaseModel):
    submission_id: int
    rank_position: int
    aura_score_at_snapshot: float
    snapshot_period: str
    captured_at_dt: Any


class ReadLeaderboardSnapshots(BaseModel):
    submission_id: int
    rank_position: int
    aura_score_at_snapshot: float
    snapshot_period: str
    captured_at_dt: Any
    class Config:
        from_attributes = True


class ModerationActions(BaseModel):
    submission_id: int
    admin_user_id: int
    action: str
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadModerationActions(BaseModel):
    submission_id: int
    admin_user_id: int
    action: str
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    notification_type: str
    title: str
    body: str
    is_read: int
    submission_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    notification_type: str
    title: str
    body: str
    is_read: int
    submission_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    credibility_tier: str
    credibility_score: float
    total_votes_cast: int
    vote_streak_days: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    credibility_tier: str
    credibility_score: float
    total_votes_cast: int
    vote_streak_days: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SubmissionFlags(BaseModel):
    submission_id: int
    flagged_by_user_id: int
    reason: str
    notes: Optional[str]=None
    resolved: int
    created_at_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None


class ReadSubmissionFlags(BaseModel):
    submission_id: int
    flagged_by_user_id: int
    reason: str
    notes: Optional[str]=None
    resolved: int
    created_at_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Submissions(BaseModel):
    user_id: int
    startup_name: str
    landing_page_url: Optional[str]=None
    screenshot_url: str
    category: str
    category_tag_2: Optional[str]=None
    aura_score: float
    total_votes: int
    hot_votes: int
    not_votes: int
    status: str
    created_at_dt: Optional[Any]=None
    approved_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSubmissions(BaseModel):
    user_id: int
    startup_name: str
    landing_page_url: Optional[str]=None
    screenshot_url: str
    category: str
    category_tag_2: Optional[str]=None
    aura_score: float
    total_votes: int
    hot_votes: int
    not_votes: int
    status: str
    created_at_dt: Optional[Any]=None
    approved_at_dt: Optional[Any]=None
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


class Votes(BaseModel):
    user_id: int
    submission_id: int
    verdict: str
    credibility_weight: float
    created_at_dt: Optional[Any]=None


class ReadVotes(BaseModel):
    user_id: int
    submission_id: int
    verdict: str
    credibility_weight: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: int = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=150)
    body: str = Field(..., max_length=100)
    is_read: int = Field(...)
    submission_id: Optional[int]=None
    created_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: int = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    credibility_tier: str = Field(..., max_length=20)
    credibility_score: Any = Field(...)
    total_votes_cast: int = Field(...)
    vote_streak_days: int = Field(...)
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



class PostModerationActions(BaseModel):
    submission_id: Union[int, float] = Field(...)
    admin_user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=20)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutModerationActionsId(BaseModel):
    id: str = Field(..., max_length=100)
    submission_id: Union[int, float] = Field(...)
    admin_user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=20)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardSnapshots(BaseModel):
    submission_id: Union[int, float] = Field(...)
    rank_position: Union[int, float] = Field(...)
    aura_score_at_snapshot: Any = Field(...)
    snapshot_period: str = Field(..., max_length=10)
    captured_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSubmissions(BaseModel):
    user_id: Union[int, float] = Field(...)
    startup_name: str = Field(..., max_length=100)
    landing_page_url: Optional[str]=None
    screenshot_url: str = Field(..., max_length=100)
    category: str = Field(..., max_length=30)
    category_tag_2: Optional[str]=None
    aura_score: Any = Field(...)
    total_votes: Union[int, float] = Field(...)
    hot_votes: Union[int, float] = Field(...)
    not_votes: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    approved_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubmissionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    startup_name: str = Field(..., max_length=100)
    landing_page_url: Optional[str]=None
    screenshot_url: str = Field(..., max_length=100)
    category: str = Field(..., max_length=30)
    category_tag_2: Optional[str]=None
    aura_score: Any = Field(...)
    total_votes: Union[int, float] = Field(...)
    hot_votes: Union[int, float] = Field(...)
    not_votes: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    approved_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=150)
    body: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    submission_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    submission_id: Union[int, float] = Field(...)
    rank_position: Union[int, float] = Field(...)
    aura_score_at_snapshot: Any = Field(...)
    snapshot_period: str = Field(..., max_length=10)
    captured_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostVotes(BaseModel):
    user_id: Union[int, float] = Field(...)
    submission_id: Union[int, float] = Field(...)
    verdict: str = Field(..., max_length=10)
    credibility_weight: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVotesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    submission_id: Union[int, float] = Field(...)
    verdict: str = Field(..., max_length=10)
    credibility_weight: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubmissionFlags(BaseModel):
    submission_id: Union[int, float] = Field(...)
    flagged_by_user_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    notes: Optional[str]=None
    resolved: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubmissionFlagsId(BaseModel):
    id: str = Field(..., max_length=100)
    submission_id: Union[int, float] = Field(...)
    flagged_by_user_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    notes: Optional[str]=None
    resolved: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    credibility_tier: str = Field(..., max_length=20)
    credibility_score: Any = Field(...)
    total_votes_cast: Union[int, float] = Field(...)
    vote_streak_days: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVotesIdQueryParams(BaseModel):
    """Query parameter validation for get_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetModerationActionsIdQueryParams(BaseModel):
    """Query parameter validation for get_moderation_actions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteModerationActionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_moderation_actions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubmissionsIdQueryParams(BaseModel):
    """Query parameter validation for get_submissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubmissionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_submissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubmissionFlagsIdQueryParams(BaseModel):
    """Query parameter validation for get_submission_flags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubmissionFlagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_submission_flags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
