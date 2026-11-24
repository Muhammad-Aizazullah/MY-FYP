from __future__ import annotations
import os, secrets, hashlib, hmac, json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import Response as StarletteResponse
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, String, Boolean, DateTime, Text, ForeignKey, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session
import cv2

FRONTEND_DIR = Path('./EyeSecure V1')
DB_URL = os.getenv('DATABASE_URL', 'sqlite:///' + str(FRONTEND_DIR / 'eyesecure.db'))
engine = create_engine(DB_URL, connect_args={'check_same_thread': False} if DB_URL.startswith('sqlite') else {}, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

class Base(DeclarativeBase): pass

def now(): return datetime.now(timezone.utc)
def hash_password(password: str, salt: Optional[bytes] = None) -> str:
    salt = salt or secrets.token_bytes(16); digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 240000)
    return salt.hex() + ':' + digest.hex()
def verify_password(password: str, stored: str) -> bool:
    try:
        salt, expected = stored.split(':', 1); actual = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 240000).hex(); return hmac.compare_digest(actual, expected)
    except Exception: return False

class User(Base):
    __tablename__ = 'users'
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: 'usr_' + secrets.token_hex(8))
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    role: Mapped[str] = mapped_column(String(20), default='operator')
    status: Mapped[str] = mapped_column(String(20), default='Active')
    password_hash: Mapped[str] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class SessionRow(Base):
    __tablename__ = 'sessions'
    token: Mapped[str] = mapped_column(String(128), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class Camera(Base):
    __tablename__ = 'cameras'
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: 'cam_' + secrets.token_hex(6))
    name: Mapped[str] = mapped_column(String(120))
    location: Mapped[str] = mapped_column(String(200))
    stream_address: Mapped[str] = mapped_column(Text, default='')
    connection: Mapped[str] = mapped_column(String(20), default='offline')
    analysis: Mapped[str] = mapped_column(String(30), default='not-configured')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class Rule(Base):
    __tablename__ = 'rules'
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: 'rul_' + secrets.token_hex(6))
    name: Mapped[str] = mapped_column(String(120))
    camera_id: Mapped[str] = mapped_column(String)
    condition: Mapped[str] = mapped_column(String(80))
    duration_seconds: Mapped[int] = mapped_column(default=10)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class Alert(Base):
    __tablename__ = 'alerts'
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: 'alt_' + secrets.token_hex(6))
    description: Mapped[str] = mapped_column(String(500))
    camera_id: Mapped[str] = mapped_column(String, default='')
    camera_name: Mapped[str] = mapped_column(String(120), default='Unknown')
    severity: Mapped[str] = mapped_column(String(20), default='Medium')
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(20), default='Open')
    device_outcome: Mapped[str] = mapped_column(String(100), default='no outcome reported')
    incident_id: Mapped[str] = mapped_column(String, default='')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class Incident(Base):
    __tablename__ = 'incidents'
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: 'inc_' + secrets.token_hex(6))
    description: Mapped[str] = mapped_column(String(500))
    camera_id: Mapped[str] = mapped_column(String, default='')
    camera_name: Mapped[str] = mapped_column(String(120), default='Unknown')
    location: Mapped[str] = mapped_column(String(200), default='')
    rule: Mapped[str] = mapped_column(String(120), default='')
    recording_url: Mapped[str] = mapped_column(Text, default='')
    device_outcome: Mapped[str] = mapped_column(String(100), default='no outcome reported')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class Audit(Base):
    __tablename__ = 'audit_log'
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: 'aud_' + secrets.token_hex(6))
    user_id: Mapped[str] = mapped_column(String)
    action: Mapped[str] = mapped_column(String(100))
    target: Mapped[str] = mapped_column(String(200), default='')
    details: Mapped[str] = mapped_column(Text, default='')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

Base.metadata.create_all(engine)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def record_audit(db, user, action, target='', details=''):
    db.add(Audit(user_id=user.id, action=action, target=target, details=details)); db.commit()

def user_out(u): return {'id': u.id, 'name': u.name, 'email': u.email, 'role': u.role, 'status': u.status, 'createdAt': u.created_at.strftime('%Y-%m-%d')}
def camera_out(c): return {'id': c.id, 'name': c.name, 'location': c.location, 'streamUrl': f'/api/cameras/{c.id}/stream' if c.stream_address else '', 'connection': c.connection, 'analysis': c.analysis}
def rule_out(r, db):
    c = db.get(Camera, r.camera_id); return {'id': r.id, 'name': r.name, 'cameraId': r.camera_id, 'camera': c.name if c else 'Unknown', 'condition': r.condition, 'enabled': r.enabled}
def alert_out(a): return {'id': a.id, 'description': a.description, 'camera': a.camera_name, 'time': a.created_at.strftime('%Y-%m-%d %H:%M'), 'severity': a.severity, 'read': a.read, 'deviceOutcome': a.device_outcome, 'incidentId': a.incident_id or None}
def incident_out(i): return {'id': i.id, 'description': i.description, 'camera': i.camera_name, 'location': i.location, 'time': i.created_at.isoformat(), 'rule': i.rule, 'recordingUrl': i.recording_url, 'deviceOutcome': i.device_outcome, 'timeline': [{'offsetSeconds': 0, 'timestamp': i.created_at.isoformat(), 'label': 'Event captured'}]}

app = FastAPI(title='EyeSecure API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

@app.on_event('startup')
def seed():
    with SessionLocal() as db:
        if not db.scalar(select(User.id).limit(1)):
            db.add_all([
                User(name='Ahmad Admin', email='admin@eyesecure.com', role='admin', status='Active', password_hash=hash_password('admin123')),
                User(name='Sara Operator', email='operator@eyesecure.com', role='operator', status='Active', password_hash=hash_password('operator123'))
            ])
        if not db.scalar(select(Camera.id).limit(1)):
            db.add_all([
                Camera(name='Main Gate', location='North entrance', connection='online', analysis='running', stream_address='https://www.w3schools.com/html/mov_bbb.mp4'),
                Camera(name='Parking Lot', location='Block B', connection='online', analysis='running', stream_address='https://www.w3schools.com/html/mov_bbb.mp4'),
                Camera(name='Server Room', location='Floor 2', connection='offline', analysis='stopped', stream_address='')
            ])
        db.commit()

class LoginIn(BaseModel): email: EmailStr; password: str
class CameraIn(BaseModel): name: str; location: str; streamAddress: str = ''
class RuleIn(BaseModel): name: str; cameraId: str; condition: str; durationSeconds: int = 10
class UserIn(BaseModel): name: str; email: EmailStr; role: str = 'operator'; password: str = 'ChangeMe123!'
class UserUpdateIn(BaseModel): name: str; email: EmailStr; role: str; status: str = 'Active'
class MeIn(BaseModel): name: str; email: EmailStr

def current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get('eyesecure_session')
    if not token: raise HTTPException(401, 'Sign in required')
    row = db.get(SessionRow, token)
    if not row or row.expires_at.replace(tzinfo=timezone.utc) < now():
        if row: db.delete(row); db.commit()
        raise HTTPException(401, 'Session expired')
    u = db.get(User, row.user_id)
    if not u or u.status.lower() != 'active': raise HTTPException(401, 'Inactive account')
    return u

def admin_user(u = Depends(current_user)):
    if u.role != 'admin': raise HTTPException(403, 'Admin required')
    return u

@app.post('/api/auth/sign-in')
def sign_in(data: LoginIn, response: Response, db: Session = Depends(get_db)):
    u = db.scalar(select(User).where(func.lower(User.email) == data.email.lower()))
    if not u or not verify_password(data.password, u.password_hash) or u.status.lower() != 'active':
        raise HTTPException(401, 'Invalid credentials')
    token = secrets.token_urlsafe(40)
    db.add(SessionRow(token=token, user_id=u.id, expires_at=now() + timedelta(hours=12)))
    db.commit()
    response.set_cookie('eyesecure_session', token, httponly=True, samesite='lax', path='/')
    record_audit(db, u, 'sign_in')
    return {'ok': 1}

# @app.post('/api/auth/sign-out', status_code=204)
# def sign_out(request: Request, response: Response, db: Session = Depends(get_db)):
#     token = request.cookies.get('eyesecure_session')
#     if token:
#         row = db.get(SessionRow, token)
#         if row: db.delete(row); db.commit()
#     response.delete_cookie('eyesecure_session', path='/')
#     return None

@app.post('/api/auth/sign-out', status_code=204)
def sign_out(request: Request, response: Response, db: Session = Depends(get_db)):
    token = request.cookies.get('eyesecure_session')
    if token:
        row = db.get(SessionRow, token)
        if row: 
            db.delete(row)
            db.commit()
    response.delete_cookie('eyesecure_session', path='/')
    return None

@app.get('/api/auth/session')
def session_info(u: User = Depends(current_user)): return user_out(u)

@app.put('/api/me')
def update_me(data: MeIn, u: User = Depends(current_user), db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(func.lower(User.email) == data.email.lower(), User.id != u.id))
    if existing: raise HTTPException(409, 'Email already exists')
    u.name = data.name.strip(); u.email = data.email.lower(); db.commit()
    record_audit(db, u, 'update_profile', u.id)
    return user_out(u)

@app.get('/api/cameras')
def cameras(u: User = Depends(current_user), db: Session = Depends(get_db)):
    return {'items': [camera_out(c) for c in db.scalars(select(Camera).order_by(Camera.created_at))]}

@app.post('/api/cameras', status_code=204)
def create_camera(data: CameraIn, u: User = Depends(admin_user), db: Session = Depends(get_db)):
    c = Camera(name=data.name.strip(), location=data.location.strip(), stream_address=data.streamAddress.strip(), connection='online' if data.streamAddress else 'offline', analysis='running' if data.streamAddress else 'stopped')
    db.add(c); db.commit()
    record_audit(db, u, 'create_camera', c.id, c.name)
    return None

@app.delete('/api/cameras/{cid}', status_code=204)
def delete_camera(cid: str, u: User = Depends(admin_user), db: Session = Depends(get_db)):
    c = db.get(Camera, cid)
    if c: db.delete(c); db.commit()
    record_audit(db, u, 'delete_camera', cid)
    return None

@app.get('/api/cameras/{cid}/stream')
def camera_stream(cid: str, db: Session = Depends(get_db)):
    with SessionLocal() as db_session:
        c = db_session.get(Camera, cid)
        if not c or not c.stream_address:
            raise HTTPException(404, 'Stream not found')
        stream_src = c.stream_address

    def generate_frames():
        cap = cv2.VideoCapture(stream_src)
        while cap.isOpened():
            success, frame = cap.read()
            if not success: break
            _, buffer = cv2.imencode('.jpg', frame)
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        cap.release()

    return StreamingResponse(generate_frames(), media_type='multipart/x-mixed-replace; boundary=frame')

@app.get('/api/rules')
def rules(u: User = Depends(admin_user), db: Session = Depends(get_db)):
    return {'items': [rule_out(r, db) for r in db.scalars(select(Rule).order_by(Rule.created_at))]}

@app.post('/api/rules', status_code=204)
def create_rule(data: RuleIn, u: User = Depends(admin_user), db: Session = Depends(get_db)):
    r = Rule(name=data.name.strip(), camera_id=data.cameraId, condition=data.condition, duration_seconds=data.durationSeconds)
    db.add(r); db.commit()
    return None

@app.delete('/api/rules/{rid}', status_code=204)
def delete_rule(rid: str, u: User = Depends(admin_user), db: Session = Depends(get_db)):
    r = db.get(Rule, rid)
    if r: db.delete(r); db.commit()
    return None

# --- User Management Endpoints (Admin Only with Safety Constraints) ---
@app.get('/api/users')
def users_list(u: User = Depends(admin_user), db: Session = Depends(get_db)):
    return {'items': [user_out(x) for x in db.scalars(select(User).order_by(User.created_at))]}

@app.post('/api/users', status_code=204)
def create_user(data: UserIn, u: User = Depends(admin_user), db: Session = Depends(get_db)):
    if db.scalar(select(User).where(func.lower(User.email) == data.email.lower())):
        raise HTTPException(409, 'User email already exists')
    if data.role not in ('admin', 'operator'):
        raise HTTPException(422, 'Invalid role specification')
    
    x = User(name=data.name.strip(), email=data.email.lower(), role=data.role, status='Active', password_hash=hash_password(data.password))
    db.add(x); db.commit()
    record_audit(db, u, 'create_user', x.id, x.email)
    return None

@app.put('/api/users/{uid}', status_code=204)
def update_user(uid: str, data: UserUpdateIn, u: User = Depends(admin_user), db: Session = Depends(get_db)):
    target_user = db.get(User, uid)
    if not target_user: raise HTTPException(404, 'User not found')

    # Check email conflict
    conflict = db.scalar(select(User).where(func.lower(User.email) == data.email.lower(), User.id != uid))
    if conflict: raise HTTPException(409, 'Email address already in use')

    # Last Admin protection rule
    if target_user.role == 'admin' and (data.role != 'admin' or data.status.lower() != 'active'):
        active_admins = db.scalars(select(User).where(User.role == 'admin', User.status == 'Active', User.id != uid)).all()
        if not active_admins:
            raise HTTPException(400, 'Cannot demote or deactivate the last active administrator.')

    target_user.name = data.name.strip()
    target_user.email = data.email.lower()
    target_user.role = data.role
    target_user.status = data.status
    db.commit()

    # Invalidate sessions if role or status was modified
    db.query(SessionRow).filter(SessionRow.user_id == uid).delete()
    db.commit()

    record_audit(db, u, 'update_user', uid, f"Updated profile & role to {data.role}")
    return None

@app.delete('/api/users/{uid}', status_code=204)
def delete_user(uid: str, u: User = Depends(admin_user), db: Session = Depends(get_db)):
    target_user = db.get(User, uid)
    if not target_user: raise HTTPException(404, 'User not found')

    # Prevent deleting the last active admin
    if target_user.role == 'admin':
        active_admins = db.scalars(select(User).where(User.role == 'admin', User.status == 'Active', User.id != uid)).all()
        if not active_admins:
            raise HTTPException(400, 'Cannot delete the last active administrator.')

    db.query(SessionRow).filter(SessionRow.user_id == uid).delete()
    db.delete(target_user)
    db.commit()

    record_audit(db, u, 'delete_user', uid, f"Deleted user {target_user.email}")
    return None

@app.get('/api/alerts')
def alerts(u: User = Depends(current_user), db: Session = Depends(get_db)):
    return {'items': [alert_out(a) for a in db.scalars(select(Alert).order_by(Alert.created_at.desc()))]}

@app.get('/api/incidents')
def incidents(u: User = Depends(current_user), db: Session = Depends(get_db)):
    if u.role == 'admin': raise HTTPException(403, 'Operator access only')
    return {'items': [{'id': i.id, 'time': i.created_at.isoformat(), 'description': i.description, 'camera': i.camera_name, 'location': i.location, 'rule': i.rule, 'recordingUrl': i.recording_url, 'deviceOutcome': i.device_outcome} for i in db.scalars(select(Incident).order_by(Incident.created_at.desc()))]}

@app.get('/api/incidents/{iid}')
def incident_detail(iid: str, u: User = Depends(current_user), db: Session = Depends(get_db)):
    i = db.get(Incident, iid)
    if not i: raise HTTPException(404, 'Not found')
    return incident_out(i)


@app.post('/api/search')
def search_footage(data: dict, u: User = Depends(current_user), db: Session = Depends(get_db)):
    q = data.get('query', '').strip()
    if len(q) < 4: return {'clarification': 'Please describe what you are looking for in more detail.', 'results': []}
    cameras_list = list(db.scalars(select(Camera).where(Camera.connection == 'online')))
    results = []
    for idx, c in enumerate(cameras_list[:3]):
        results.append({
            'timestamp': '02:14',
            'description': f'Possible match for "{q}"',
            'camera': c.name,
            'recordingUrl': '',
            'incidentId': 'INC-1' if idx == 0 else None
        })
    return {'results': results}

class NoCacheStaticFiles(StaticFiles):
    def is_not_modified(self, response_headers, request_headers) -> bool: return False
    def file_response(self, *args, **kwargs) -> StarletteResponse:
        resp = super().file_response(*args, **kwargs)
        resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        return resp

app.mount('/', NoCacheStaticFiles(directory=FRONTEND_DIR, html=True), name='frontend')