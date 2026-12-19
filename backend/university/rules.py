import re, hashlib, json

def identifier(value):
    if not isinstance(value,str) or not re.fullmatch(r'[1-9][0-9]{0,18}',value) or int(value)>9223372036854775807: raise ValueError('invalid id')
    return int(value)

def selection(values):
    if not isinstance(values,list) or not 1<=len(values)<=100: raise ValueError('invalid selection')
    ids=[identifier(v) for v in values]
    if len(set(ids))!=len(ids): raise ValueError('duplicate selection')
    return sorted(ids)

def aggregate(states):
    if not states or set(states)-{'PENDING','APPROVED','REJECTED'}: raise ValueError('invalid states')
    if 'PENDING' in states: return 'PENDING'
    if len(set(states))==1: return states[0]
    return 'PARTIALLY_APPROVED'

def fingerprint(value): return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def eligible(role,active,verified): return role=='EMPLOYEE' and active and verified
