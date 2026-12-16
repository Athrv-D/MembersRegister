import hmac
import os
from contextlib import asynccontextmanager
from datetime import date

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from .database import Base, engine, get_db
from .models import Member
from .schemas import (
    DashboardResponse,
    LoginRequest,
    MemberCreate,
    MemberListResponse,
    MemberResponse,
    MemberUpdate,
)

load_dotenv()

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
SESSION_SECRET = os.getenv("SESSION_SECRET", "")
APP_ENV = os.getenv("APP_ENV", "development").lower()
COOKIE_SECURE = APP_ENV == "production"


@asynccontextmanager
async def lifespan(_: FastAPI):
    if not ADMIN_PASSWORD:
        raise RuntimeError("Set ADMIN_PASSWORD in your environment before starting the app.")
    if not SESSION_SECRET or SESSION_SECRET == "replace-with-a-long-random-secret":
        if APP_ENV == "production":
            raise RuntimeError("Set a strong SESSION_SECRET before production deployment.")
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Members Register",
    description="Private member register for a single administrator.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET or "development-only-change-this-secret",
    session_cookie="members_register_session",
    max_age=60 * 60 * 8,
    same_site="lax",
    https_only=COOKIE_SECURE,
)


def require_admin(request: Request) -> None:
    if request.session.get("admin") is not True:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please sign in to continue.",
        )


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/auth/login")
def login(payload: LoginRequest, request: Request):
    username_ok = hmac.compare_digest(payload.username, ADMIN_USERNAME)
    password_ok = hmac.compare_digest(payload.password, ADMIN_PASSWORD)
    if not (username_ok and password_ok):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
        )

    request.session.clear()
    request.session["admin"] = True
    return {"authenticated": True}


@app.post("/api/auth/logout")
def logout(request: Request, _: None = Depends(require_admin)):
    request.session.clear()
    return {"success": True}


@app.get("/api/auth/me")
def current_admin(_: None = Depends(require_admin)):
    return {"authenticated": True, "username": ADMIN_USERNAME}


@app.get("/api/dashboard", response_model=DashboardResponse)
def dashboard(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    today = date.today()
    first_day = today.replace(day=1)
    total = db.scalar(select(func.count()).select_from(Member)) or 0
    added = db.scalar(
        select(func.count()).select_from(Member).where(Member.join_date >= first_day)
    ) or 0
    return DashboardResponse(total_members=total, added_this_month=added)


@app.get("/api/members", response_model=MemberListResponse)
def list_members(
    q: str = Query(default="", max_length=150),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    statement = select(Member)
    count_statement = select(func.count()).select_from(Member)

    search = q.strip()
    if search:
        pattern = f"%{search}%"
        condition = or_(
            Member.name.ilike(pattern),
            Member.phone.ilike(pattern),
        )
        statement = statement.where(condition)
        count_statement = count_statement.where(condition)

    total = db.scalar(count_statement) or 0
    members = db.scalars(
        statement.order_by(Member.name.asc(), Member.id.asc()).limit(limit).offset(offset)
    ).all()

    return MemberListResponse(
        items=members,
        total=total,
        limit=limit,
        offset=offset,
    )


@app.post("/api/members", response_model=MemberResponse, status_code=status.HTTP_201_CREATED)
def create_member(
    payload: MemberCreate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    values = payload.model_dump()
    values["name"] = values["name"].strip()
    if not values["name"]:
        raise HTTPException(status_code=422, detail="Member name is required.")

    member = Member(**values)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@app.get("/api/members/{member_id}", response_model=MemberResponse)
def get_member(
    member_id: int,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    member = db.get(Member, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found.")
    return member


@app.put("/api/members/{member_id}", response_model=MemberResponse)
def update_member(
    member_id: int,
    payload: MemberUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    member = db.get(Member, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found.")

    values = payload.model_dump()
    values["name"] = values["name"].strip()
    if not values["name"]:
        raise HTTPException(status_code=422, detail="Member name is required.")

    for field, value in values.items():
        setattr(member, field, value)

    db.commit()
    db.refresh(member)
    return member


@app.delete("/api/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_member(
    member_id: int,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    member = db.get(Member, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found.")

    db.delete(member)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/", include_in_schema=False)
def index():
    return FileResponse("static/index.html")


app.mount("/static", StaticFiles(directory="static"), name="static")
