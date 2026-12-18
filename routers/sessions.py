from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from auth import verify_token
import database
from schemas import SessionCreate, SessionMode, SessionResponse, SessionUpdate

router = APIRouter(
    prefix="/sessions",
    tags=["Study Sessions"],
    dependencies=[Depends(verify_token)],
)


@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(payload: SessionCreate) -> dict[str, Any]:
    return await database.create_session(payload.model_dump())


@router.get("", response_model=list[SessionResponse])
async def list_sessions(
    mode: Optional[SessionMode] = Query(default=None),
    is_active: Optional[bool] = Query(default=None),
) -> list[dict[str, Any]]:
    return await database.get_all_sessions(mode=mode, is_active=is_active)


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: int) -> dict[str, Any]:
    session = await database.get_session_by_id(session_id)
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session with id {session_id} not found",
        )
    return session


@router.patch("/{session_id}", response_model=SessionResponse)
async def patch_session(session_id: int, payload: SessionUpdate) -> dict[str, Any]:
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one non-null field to update",
        )
    updated = await database.update_session(session_id, updates)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session with id {session_id} not found",
        )
    return updated


@router.delete("/{session_id}")
async def remove_session(session_id: int) -> dict[str, str]:
    deleted = await database.delete_session(session_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session with id {session_id} not found",
        )
    return {"detail": f"Session {session_id} deleted successfully"}