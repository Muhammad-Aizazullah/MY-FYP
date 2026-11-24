"""DEV-ONLY FastAPI backend for the EyeSecure frontend. In-memory data, cookie sessions, role comes from the account's email.
Not production: replace the in-memory store and dev-users.json with a real database and hashed passwords."""
import hmac, json, secrets, uuid
from typing import Optional
from pathlib import Path
from fastapi import APIRouter, Cookie, Depends, FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE = Path(__file__).parent
USERS = json.loads((BASE / "dev-users.json").read_text())
SESS: dict = {}
DB = {"cameras": [], "rules": [], "alerts": [], "incidents": [],
      "users": [{**{k: u[k] for k in ("id", "name", "email", "role")}, "status": "active"} for u in USERS]}
app = FastAPI(); api = APIRouter(prefix="/api")

def me(sid: Optional[str] = Cookie(None)):
    u = SESS.get(sid)
    if not u: raise HTTPException(401)
    return u
def need(role):
    def dep(u=Depends(me)):
        if u["role"] != role: raise HTTPException(403)
        return u
    return dep
admin, operator = need("admin"), need("operator")
def rm(k, i): DB[k][:] = [x for x in DB[k] if x["id"] != i]
def new(k, d): d = {"id": str(uuid.uuid4()), **d}; DB[k].append(d); return d

class Login(BaseModel): email: str; password: str
class Profile(BaseModel): name: str; email: str
class Cam(BaseModel): name: str; location: str; streamAddress: str
class Rule(BaseModel): name: str; cameraId: str; condition: str; durationSeconds: int
class NewUser(BaseModel): name: str; email: str; role: str


@api.post("/auth/sign-in", status_code=204)
def sign_in(b: Login, res: Response):
    u = next((x for x in USERS if x["email"] == b.email.lower() and hmac.compare_digest(x["password"], b.password)), None)
    if not u: raise HTTPException(401)
    s = secrets.token_hex(16); SESS[s] = u
    res.set_cookie("sid", s, httponly=True, samesite="strict")
@api.post("/auth/sign-out", status_code=204)
def sign_out(res: Response, sid: Optional[str] = Cookie(None)):
    SESS.pop(sid, None); res.delete_cookie("sid")
@api.get("/auth/session")
def session(u=Depends(me)): return {k: u[k] for k in ("id", "name", "email", "role")}
@api.put("/me")
def put_me(b: Profile, u=Depends(admin)):
    u["name"], u["email"] = b.name, b.email.lower(); return {"name": u["name"], "email": u["email"]}

@api.get("/cameras")
def cams(u=Depends(me)): return {"items": DB["cameras"]}
@api.post("/cameras", status_code=201)
def add_cam(b: Cam, u=Depends(admin)):  # connection state is unknown until a real stream service reports it
    return new("cameras", {"name": b.name, "location": b.location, "connection": "offline", "analysis": "unavailable"})
@api.delete("/cameras/{i}", status_code=204)
def del_cam(i: str, u=Depends(admin)): rm("cameras", i)

@api.get("/rules")
def rules(u=Depends(admin)): return {"items": DB["rules"]}
@api.post("/rules", status_code=201)
def add_rule(b: Rule, u=Depends(admin)):
    if not any(c["id"] == b.cameraId for c in DB["cameras"]): raise HTTPException(422)
    return new("rules", {"name": b.name, "camera": b.cameraId, "condition": b.condition, "enabled": True})
@api.delete("/rules/{i}", status_code=204)
def del_rule(i: str, u=Depends(admin)): rm("rules", i)

@api.get("/users")
def users(u=Depends(admin)): return {"items": DB["users"]}
@api.post("/users", status_code=201)
def add_user(b: NewUser, u=Depends(admin)):
    if b.role not in ("admin", "operator"): raise HTTPException(422)
    if any(x["email"] == b.email.lower() for x in DB["users"]): raise HTTPException(409)
    return new("users", {"name": b.name, "email": b.email.lower(), "role": b.role, "status": "active"})
@api.delete("/users/{i}", status_code=204)
def del_user(i: str, u=Depends(admin)):
    t = next((x for x in DB["users"] if x["id"] == i), None)
    if t and t["role"] == "admin" and sum(x["role"] == "admin" for x in DB["users"]) < 2: raise HTTPException(409)  # keep the last Admin
    rm("users", i)

@api.get("/alerts")
def alerts(u=Depends(me)): return {"items": DB["alerts"]}
@api.get("/incidents")
def incidents(u=Depends(operator)): return {"items": DB["incidents"]}
@api.get("/incidents/{i}")
def incident(i: str, u=Depends(operator)):
    x = next((v for v in DB["incidents"] if v["id"] == i), None)
    if not x: raise HTTPException(404)
    return x
@api.post("/search")
def search(b: dict, u=Depends(operator)): return {"results": []}  # real search/AI service plugs in here

app.include_router(api)
app.mount("/css", StaticFiles(directory=BASE / "css")); app.mount("/js", StaticFiles(directory=BASE / "js"))
@app.get("/")
def index(): return FileResponse(BASE / "index.html")
