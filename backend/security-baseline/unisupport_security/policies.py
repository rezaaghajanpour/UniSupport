"""Pure authorization policies. Inputs MUST be loaded from trusted DB rows."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Actor:
    id: int
    role: str
    active: bool
    verified: bool = False
    approved: bool = False

@dataclass(frozen=True)
class Ticket:
    id: int
    creator_id: int
    status: str

@dataclass(frozen=True)
class Assignment:
    id: int
    ticket_id: int
    assignee_id: int
    active: bool

@dataclass(frozen=True)
class Message:
    ticket_id: int
    assignment_id: int | None
    kind: str


def admin(a):
    return a.active and a.role == 'ADMIN' and a.verified


def assigned(a, t, p):
    return bool(a.active and a.verified and a.role in {'EMPLOYEE','TEACHER'}
                and (a.role != 'TEACHER' or a.approved) and p and p.active
                and p.ticket_id == t.id and p.assignee_id == a.id)


def owner(a,t):
    return a.active and a.verified and a.role == 'STUDENT' and a.id == t.creator_id


def can_view_ticket(a,t,p=None):
    return admin(a) or owner(a,t) or assigned(a,t,p)


def can_view_message(a,t,m,p=None):
    if m.ticket_id != t.id or m.kind not in {'INITIAL','REPLY','SYSTEM'}:
        return False
    if admin(a): return True
    if m.kind == 'SYSTEM': return False  # expose only separately sanitized events
    if owner(a,t): return True
    return assigned(a,t,p) and (m.kind == 'INITIAL' or m.assignment_id == p.id)


def can_view_handover(a,t,p):
    return bool(p and p.ticket_id == t.id and (admin(a) or assigned(a,t,p)))


def can_download(a,t,m,scan_status,p=None):
    return scan_status == 'CLEAN' and can_view_message(a,t,m,p)


def can_reply(a,t,p=None):
    return t.status in {'NEW','IN_PROGRESS','WAITING_FOR_STUDENT','WAITING_FOR_EMPLOYEE','REOPENED'} and can_view_ticket(a,t,p)


def can_create(a):
    return a.active and a.verified and a.role == 'STUDENT'


def can_view_private(a,person_account_ids):
    return admin(a) or (a.active and a.verified and a.id in person_account_ids)
