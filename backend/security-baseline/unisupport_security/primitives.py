import hashlib
import hmac
import secrets
from datetime import timedelta


def password_errors(value):
    errors=[]
    if not 15 <= len(value) <= 128: errors.append('length')
    if not any('A' <= c <= 'Z' for c in value): errors.append('uppercase')
    if not any('a' <= c <= 'z' for c in value): errors.append('lowercase')
    if not any('0' <= c <= '9' for c in value): errors.append('digit')
    return errors


def new_reset_token():
    token=secrets.token_urlsafe(32)
    return token, token_digest(token)


def token_digest(token):
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def valid_reset(token, digest, expires_at, now, *, approved, used, revoked):
    return bool(approved and not used and not revoked and digest and expires_at
                and now < expires_at and hmac.compare_digest(token_digest(token),digest))


def session_valid(now, issued, last_activity, *, admin=False, revoked=False):
    idle=timedelta(minutes=30 if admin else 60)
    maximum=timedelta(hours=8 if admin else 12)
    return not revoked and issued <= last_activity <= now and now-issued < maximum and now-last_activity < idle


def identity_lookup(normalized_id, key):
    if len(key)<32: raise ValueError('HMAC key must be at least 32 bytes')
    return hmac.new(key, normalized_id.encode(), hashlib.sha256).hexdigest()


