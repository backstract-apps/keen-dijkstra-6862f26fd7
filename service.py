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

    secret_key = """bc9jC-FthsMvUU9Z3QUPYKlTshFPhnoiybSA6DQb1U0="""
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

    secret_key = """bc9jC-FthsMvUU9Z3QUPYKlTshFPhnoiybSA6DQb1U0="""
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


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    submission_id: Union[int, float] = raw_data.submission_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "read_at_dt": read_at_dt,
        "created_at_dt": created_at_dt,
        "submission_id": submission_id,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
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


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    credibility_tier: str = raw_data.credibility_tier
    credibility_score: float = raw_data.credibility_score
    total_votes_cast: Union[int, float] = raw_data.total_votes_cast
    vote_streak_days: Union[int, float] = raw_data.vote_streak_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "credibility_tier": credibility_tier,
        "total_votes_cast": total_votes_cast,
        "vote_streak_days": vote_streak_days,
        "credibility_score": credibility_score,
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


async def get_votes(
    request: Request,
    db: Session,
):

    query = db.query(models.Votes)

    votes_all = query.all()
    votes_all = (
        [new_data.to_dict() for new_data in votes_all] if votes_all else votes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_all": votes_all},
    }
    return res


async def get_votes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Votes)
    query = query.filter(and_(models.Votes.id == id))

    votes_one = query.first()

    votes_one = (
        (votes_one.to_dict() if hasattr(votes_one, "to_dict") else vars(votes_one))
        if votes_one
        else votes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_one": votes_one},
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


async def get_moderation_actions(
    request: Request,
    db: Session,
):

    query = db.query(models.ModerationActions)

    moderation_actions_all = query.all()
    moderation_actions_all = (
        [new_data.to_dict() for new_data in moderation_actions_all]
        if moderation_actions_all
        else moderation_actions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_actions_all": moderation_actions_all},
    }
    return res


async def get_moderation_actions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ModerationActions)
    query = query.filter(and_(models.ModerationActions.id == id))

    moderation_actions_one = query.first()

    moderation_actions_one = (
        (
            moderation_actions_one.to_dict()
            if hasattr(moderation_actions_one, "to_dict")
            else vars(moderation_actions_one)
        )
        if moderation_actions_one
        else moderation_actions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_actions_one": moderation_actions_one},
    }
    return res


async def post_moderation_actions(
    request: Request,
    db: Session,
    raw_data: schemas.PostModerationActions,
):
    submission_id: Union[int, float] = raw_data.submission_id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action: str = raw_data.action
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "action": action,
        "admin_user_id": admin_user_id,
        "created_at_dt": created_at_dt,
        "submission_id": submission_id,
    }
    new_moderation_actions = models.ModerationActions(**record_to_be_added)
    db.add(new_moderation_actions)
    db.commit()
    db.refresh(new_moderation_actions)
    moderation_actions_inserted_record = new_moderation_actions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "moderation_actions_inserted_record": moderation_actions_inserted_record
        },
    }
    return res


async def put_moderation_actions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutModerationActionsId,
):
    id: str = raw_data.id
    submission_id: Union[int, float] = raw_data.submission_id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action: str = raw_data.action
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ModerationActions)
    query = query.filter(and_(models.ModerationActions.id == id))
    moderation_actions_edited_record = query.first()

    if moderation_actions_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "action": action,
            "admin_user_id": admin_user_id,
            "created_at_dt": created_at_dt,
            "submission_id": submission_id,
        }.items():
            setattr(moderation_actions_edited_record, key, value)

        db.commit()

        db.refresh(moderation_actions_edited_record)

        moderation_actions_edited_record = (
            moderation_actions_edited_record.to_dict()
            if hasattr(moderation_actions_edited_record, "to_dict")
            else vars(moderation_actions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_actions_edited_record": moderation_actions_edited_record},
    }
    return res


async def delete_moderation_actions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ModerationActions)
    query = query.filter(and_(models.ModerationActions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        moderation_actions_deleted = record_to_delete.to_dict()
    else:
        moderation_actions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_actions_deleted": moderation_actions_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJob21pLm5pLmQucGEuZEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIzZjI3YTJlMDczYzY0OTIxODZiNWFjYWMzYmY0OTExMyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICIzZjI3YTJlMDczYzY0OTIxODZiNWFjYWMzYmY0OTExMyIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTg4NjIyNiwgImV4cGlyeV90aW1lIjogMTc4MTg4NjIyNn1UINSqkU3PtQ7Mg9Xc-hzWnNFMkQ8xPt5gPjMv9_kYmyGfYEFxofm-qPl1tadGL2rKLC-kAbS_Oj9Pjlk5xucA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_ae7ad71e81444a90a5ce55fde459b45d",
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


async def get_leaderboard_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardSnapshots)

    leaderboard_snapshots_all = query.all()
    leaderboard_snapshots_all = (
        [new_data.to_dict() for new_data in leaderboard_snapshots_all]
        if leaderboard_snapshots_all
        else leaderboard_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_snapshots_all": leaderboard_snapshots_all},
    }
    return res


async def get_leaderboard_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardSnapshots)
    query = query.filter(and_(models.LeaderboardSnapshots.id == id))

    leaderboard_snapshots_one = query.first()

    leaderboard_snapshots_one = (
        (
            leaderboard_snapshots_one.to_dict()
            if hasattr(leaderboard_snapshots_one, "to_dict")
            else vars(leaderboard_snapshots_one)
        )
        if leaderboard_snapshots_one
        else leaderboard_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_snapshots_one": leaderboard_snapshots_one},
    }
    return res


async def post_leaderboard_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardSnapshots,
):
    submission_id: Union[int, float] = raw_data.submission_id
    rank_position: Union[int, float] = raw_data.rank_position
    aura_score_at_snapshot: float = raw_data.aura_score_at_snapshot
    snapshot_period: str = raw_data.snapshot_period
    captured_at_dt: str = convert_to_datetime(raw_data.captured_at_dt)

    record_to_be_added = {
        "rank_position": rank_position,
        "submission_id": submission_id,
        "captured_at_dt": captured_at_dt,
        "snapshot_period": snapshot_period,
        "aura_score_at_snapshot": aura_score_at_snapshot,
    }
    new_leaderboard_snapshots = models.LeaderboardSnapshots(**record_to_be_added)
    db.add(new_leaderboard_snapshots)
    db.commit()
    db.refresh(new_leaderboard_snapshots)
    leaderboard_snapshots_inserted_record = new_leaderboard_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_snapshots_inserted_record": leaderboard_snapshots_inserted_record
        },
    }
    return res


async def get_submissions(
    request: Request,
    db: Session,
):

    query = db.query(models.Submissions)

    submissions_all = query.all()
    submissions_all = (
        [new_data.to_dict() for new_data in submissions_all]
        if submissions_all
        else submissions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_all": submissions_all},
    }
    return res


async def get_submissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Submissions)
    query = query.filter(and_(models.Submissions.id == id))

    submissions_one = query.first()

    submissions_one = (
        (
            submissions_one.to_dict()
            if hasattr(submissions_one, "to_dict")
            else vars(submissions_one)
        )
        if submissions_one
        else submissions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_one": submissions_one},
    }
    return res


async def post_submissions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubmissions,
):
    user_id: Union[int, float] = raw_data.user_id
    startup_name: str = raw_data.startup_name
    landing_page_url: str = raw_data.landing_page_url
    screenshot_url: str = raw_data.screenshot_url
    category: str = raw_data.category
    category_tag_2: str = raw_data.category_tag_2
    aura_score: float = raw_data.aura_score
    total_votes: Union[int, float] = raw_data.total_votes
    hot_votes: Union[int, float] = raw_data.hot_votes
    not_votes: Union[int, float] = raw_data.not_votes
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    approved_at_dt: str = convert_to_datetime(raw_data.approved_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "category": category,
        "hot_votes": hot_votes,
        "not_votes": not_votes,
        "aura_score": aura_score,
        "total_votes": total_votes,
        "startup_name": startup_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "approved_at_dt": approved_at_dt,
        "category_tag_2": category_tag_2,
        "screenshot_url": screenshot_url,
        "landing_page_url": landing_page_url,
    }
    new_submissions = models.Submissions(**record_to_be_added)
    db.add(new_submissions)
    db.commit()
    db.refresh(new_submissions)
    submissions_inserted_record = new_submissions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_inserted_record": submissions_inserted_record},
    }
    return res


async def put_submissions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubmissionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    startup_name: str = raw_data.startup_name
    landing_page_url: str = raw_data.landing_page_url
    screenshot_url: str = raw_data.screenshot_url
    category: str = raw_data.category
    category_tag_2: str = raw_data.category_tag_2
    aura_score: float = raw_data.aura_score
    total_votes: Union[int, float] = raw_data.total_votes
    hot_votes: Union[int, float] = raw_data.hot_votes
    not_votes: Union[int, float] = raw_data.not_votes
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    approved_at_dt: str = convert_to_datetime(raw_data.approved_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Submissions)
    query = query.filter(and_(models.Submissions.id == id))
    submissions_edited_record = query.first()

    if submissions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "category": category,
            "hot_votes": hot_votes,
            "not_votes": not_votes,
            "aura_score": aura_score,
            "total_votes": total_votes,
            "startup_name": startup_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "approved_at_dt": approved_at_dt,
            "category_tag_2": category_tag_2,
            "screenshot_url": screenshot_url,
            "landing_page_url": landing_page_url,
        }.items():
            setattr(submissions_edited_record, key, value)

        db.commit()

        db.refresh(submissions_edited_record)

        submissions_edited_record = (
            submissions_edited_record.to_dict()
            if hasattr(submissions_edited_record, "to_dict")
            else vars(submissions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_edited_record": submissions_edited_record},
    }
    return res


async def delete_submissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Submissions)
    query = query.filter(and_(models.Submissions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        submissions_deleted = record_to_delete.to_dict()
    else:
        submissions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_deleted": submissions_deleted},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    submission_id: Union[int, float] = raw_data.submission_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "read_at_dt": read_at_dt,
            "created_at_dt": created_at_dt,
            "submission_id": submission_id,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def put_leaderboard_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardSnapshotsId,
):
    id: str = raw_data.id
    submission_id: Union[int, float] = raw_data.submission_id
    rank_position: Union[int, float] = raw_data.rank_position
    aura_score_at_snapshot: float = raw_data.aura_score_at_snapshot
    snapshot_period: str = raw_data.snapshot_period
    captured_at_dt: str = convert_to_datetime(raw_data.captured_at_dt)

    query = db.query(models.LeaderboardSnapshots)
    query = query.filter(and_(models.LeaderboardSnapshots.id == id))
    leaderboard_snapshots_edited_record = query.first()

    if leaderboard_snapshots_edited_record:
        for key, value in {
            "id": id,
            "rank_position": rank_position,
            "submission_id": submission_id,
            "captured_at_dt": captured_at_dt,
            "snapshot_period": snapshot_period,
            "aura_score_at_snapshot": aura_score_at_snapshot,
        }.items():
            setattr(leaderboard_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_snapshots_edited_record)

        leaderboard_snapshots_edited_record = (
            leaderboard_snapshots_edited_record.to_dict()
            if hasattr(leaderboard_snapshots_edited_record, "to_dict")
            else vars(leaderboard_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_snapshots_edited_record": leaderboard_snapshots_edited_record
        },
    }
    return res


async def delete_leaderboard_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardSnapshots)
    query = query.filter(and_(models.LeaderboardSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_snapshots_deleted = record_to_delete.to_dict()
    else:
        leaderboard_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_snapshots_deleted": leaderboard_snapshots_deleted},
    }
    return res


async def post_votes(
    request: Request,
    db: Session,
    raw_data: schemas.PostVotes,
):
    user_id: Union[int, float] = raw_data.user_id
    submission_id: Union[int, float] = raw_data.submission_id
    verdict: str = raw_data.verdict
    credibility_weight: float = raw_data.credibility_weight
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "verdict": verdict,
        "created_at_dt": created_at_dt,
        "submission_id": submission_id,
        "credibility_weight": credibility_weight,
    }
    new_votes = models.Votes(**record_to_be_added)
    db.add(new_votes)
    db.commit()
    db.refresh(new_votes)
    votes_inserted_record = new_votes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_inserted_record": votes_inserted_record},
    }
    return res


async def put_votes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVotesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    submission_id: Union[int, float] = raw_data.submission_id
    verdict: str = raw_data.verdict
    credibility_weight: float = raw_data.credibility_weight
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Votes)
    query = query.filter(and_(models.Votes.id == id))
    votes_edited_record = query.first()

    if votes_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "verdict": verdict,
            "created_at_dt": created_at_dt,
            "submission_id": submission_id,
            "credibility_weight": credibility_weight,
        }.items():
            setattr(votes_edited_record, key, value)

        db.commit()

        db.refresh(votes_edited_record)

        votes_edited_record = (
            votes_edited_record.to_dict()
            if hasattr(votes_edited_record, "to_dict")
            else vars(votes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_edited_record": votes_edited_record},
    }
    return res


async def delete_votes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Votes)
    query = query.filter(and_(models.Votes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        votes_deleted = record_to_delete.to_dict()
    else:
        votes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_deleted": votes_deleted},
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


async def get_submission_flags(
    request: Request,
    db: Session,
):

    query = db.query(models.SubmissionFlags)

    submission_flags_all = query.all()
    submission_flags_all = (
        [new_data.to_dict() for new_data in submission_flags_all]
        if submission_flags_all
        else submission_flags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submission_flags_all": submission_flags_all},
    }
    return res


async def get_submission_flags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubmissionFlags)
    query = query.filter(and_(models.SubmissionFlags.id == id))

    submission_flags_one = query.first()

    submission_flags_one = (
        (
            submission_flags_one.to_dict()
            if hasattr(submission_flags_one, "to_dict")
            else vars(submission_flags_one)
        )
        if submission_flags_one
        else submission_flags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submission_flags_one": submission_flags_one},
    }
    return res


async def post_submission_flags(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubmissionFlags,
):
    submission_id: Union[int, float] = raw_data.submission_id
    flagged_by_user_id: Union[int, float] = raw_data.flagged_by_user_id
    reason: str = raw_data.reason
    notes: str = raw_data.notes
    resolved: Union[int, float] = raw_data.resolved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    record_to_be_added = {
        "notes": notes,
        "reason": reason,
        "resolved": resolved,
        "created_at_dt": created_at_dt,
        "submission_id": submission_id,
        "resolved_at_dt": resolved_at_dt,
        "flagged_by_user_id": flagged_by_user_id,
    }
    new_submission_flags = models.SubmissionFlags(**record_to_be_added)
    db.add(new_submission_flags)
    db.commit()
    db.refresh(new_submission_flags)
    submission_flags_inserted_record = new_submission_flags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submission_flags_inserted_record": submission_flags_inserted_record},
    }
    return res


async def put_submission_flags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubmissionFlagsId,
):
    id: str = raw_data.id
    submission_id: Union[int, float] = raw_data.submission_id
    flagged_by_user_id: Union[int, float] = raw_data.flagged_by_user_id
    reason: str = raw_data.reason
    notes: str = raw_data.notes
    resolved: Union[int, float] = raw_data.resolved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    query = db.query(models.SubmissionFlags)
    query = query.filter(and_(models.SubmissionFlags.id == id))
    submission_flags_edited_record = query.first()

    if submission_flags_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "reason": reason,
            "resolved": resolved,
            "created_at_dt": created_at_dt,
            "submission_id": submission_id,
            "resolved_at_dt": resolved_at_dt,
            "flagged_by_user_id": flagged_by_user_id,
        }.items():
            setattr(submission_flags_edited_record, key, value)

        db.commit()

        db.refresh(submission_flags_edited_record)

        submission_flags_edited_record = (
            submission_flags_edited_record.to_dict()
            if hasattr(submission_flags_edited_record, "to_dict")
            else vars(submission_flags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submission_flags_edited_record": submission_flags_edited_record},
    }
    return res


async def delete_submission_flags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubmissionFlags)
    query = query.filter(and_(models.SubmissionFlags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        submission_flags_deleted = record_to_delete.to_dict()
    else:
        submission_flags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submission_flags_deleted": submission_flags_deleted},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    credibility_tier: str = raw_data.credibility_tier
    credibility_score: float = raw_data.credibility_score
    total_votes_cast: Union[int, float] = raw_data.total_votes_cast
    vote_streak_days: Union[int, float] = raw_data.vote_streak_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "credibility_tier": credibility_tier,
            "total_votes_cast": total_votes_cast,
            "vote_streak_days": vote_streak_days,
            "credibility_score": credibility_score,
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
            """bc9jC-FthsMvUU9Z3QUPYKlTshFPhnoiybSA6DQb1U0=""",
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
