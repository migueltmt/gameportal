import hashlib
import hmac
import secrets
import time

from fastapi import HTTPException, Request, Response

from . import config, db


def hash_password(password: str, salt: bytes | None = None, iterations: int | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    it = iterations or config.PBKDF2_ITERATIONS
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, it)
    return f"pbkdf2_sha256${it}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, it, salt, dk = stored.split("$")
        calc = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(it))
        return hmac.compare_digest(calc.hex(), dk)
    except Exception:
        return False


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def is_configured() -> bool:
    return db.get_setting("password_hash") is not None


def check_lock(ip: str) -> None:
    with db.cur() as c:
        r = c.execute("SELECT locked_until FROM login_attempts WHERE ip=?", (ip,)).fetchone()
    if r and r["locked_until"] > time.time():
        wait = int(r["locked_until"] - time.time())
        raise HTTPException(429, detail={"error": "too_many_attempts", "retry_after": wait})


def register_fail(ip: str) -> None:
    now = time.time()
    with db.cur() as c:
        r = c.execute("SELECT fails, last_fail FROM login_attempts WHERE ip=?", (ip,)).fetchone()
        fails = 1
        if r and now - r["last_fail"] < config.LOCK_SECONDS:
            fails = r["fails"] + 1
        locked = now + config.LOCK_SECONDS if fails >= config.LOCK_MAX_FAILS else 0
        c.execute(
            "INSERT INTO login_attempts(ip,fails,locked_until,last_fail) VALUES(?,?,?,?) "
            "ON CONFLICT(ip) DO UPDATE SET fails=excluded.fails, locked_until=excluded.locked_until, last_fail=excluded.last_fail",
            (ip, fails, locked, now),
        )


def clear_fails(ip: str) -> None:
    with db.cur() as c:
        c.execute("DELETE FROM login_attempts WHERE ip=?", (ip,))


def _th(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(response: Response) -> None:
    token = secrets.token_urlsafe(32)
    with db.cur() as c:
        c.execute("DELETE FROM sessions WHERE expires_at < ?", (time.time(),))
        c.execute("INSERT INTO sessions(token_hash,expires_at) VALUES(?,?)", (_th(token), time.time() + config.SESSION_TTL))
    response.set_cookie("gp_session", token, max_age=config.SESSION_TTL, httponly=True, samesite="lax",
                        secure=config.COOKIE_SECURE, path="/")


def destroy_session(request: Request, response: Response) -> None:
    tok = request.cookies.get("gp_session")
    if tok:
        with db.cur() as c:
            c.execute("DELETE FROM sessions WHERE token_hash=?", (_th(tok),))
    response.delete_cookie("gp_session", path="/")


def require_session(request: Request) -> None:
    tok = request.cookies.get("gp_session")
    if tok:
        with db.cur() as c:
            r = c.execute("SELECT expires_at FROM sessions WHERE token_hash=?", (_th(tok),)).fetchone()
        if r and r["expires_at"] > time.time():
            return
    raise HTTPException(401, detail={"error": "unauthorized"})
