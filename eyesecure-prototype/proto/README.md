# EyeSecure prototype (revised)
Set `window.EYESECURE_API` (default `/api`). Expected endpoints (proposed, not implemented): `GET /auth/session`, `POST /auth/sign-in|sign-out`, `GET /cameras|alerts|incidents|rules|users` (`{items:[]}`), `GET /incidents/:id`, `POST|DELETE /cameras|rules|users`, `PUT /me`, `POST /search`. Auth is a server-managed cookie session; the backend must enforce roles.

## Run locally
`node server.js` then open http://localhost:8080 (do not open index.html directly). Dev accounts are in `dev-users.json` (dev only; email decides the role). The dev server keeps data in memory and has no cameras/alerts until you add them.

## Run with FastAPI (replaces the old Node dev server)
`py -m pip install -r requirements.txt` then `py -m uvicorn main:app --port 8080` and open http://localhost:8080. Docs: http://localhost:8080/docs.
