"""Bounded in-process cache. No credentials are persisted."""
import hashlib,json,threading,time,urllib.request,urllib.error
from collections import OrderedDict
from contextlib import contextmanager
from contextvars import ContextVar

# Standalone legacy callers retain their existing retry behaviour.
_policy=ContextVar('ai_policy',default=None)

@contextmanager
def request_policy(timeout,retries):
    if not (1<=timeout<=86400 and 0<=retries<=3):
        raise ValueError('Cấu hình thời gian hoặc số lần thử không hợp lệ.')
    token=_policy.set((timeout,retries))
    try:
        yield
    finally:
        _policy.reset(token)

def attempts():
    return range(1+(_policy.get() or (None,1))[1])

def completion_request(body,key):
    payload=body if isinstance(body,bytes) else json.dumps(body).encode()
    return urllib.request.Request('https://api.openai.com/v1/chat/completions',payload,
        {'Authorization':'Bearer '+key,'Content-Type':'application/json'})
from copy import deepcopy

_locks=[threading.Lock() for _ in range(32)]
_cache=OrderedDict()
_guard=threading.Lock()

@contextmanager
def singleflight(key):
    with _locks[hash(str(key))%len(_locks)]:
        yield

_usage={'calls':0,'tokens':0}
def usage():
    with _guard:return _usage.copy()

def fetch(req,timeout):
    if _policy.get():
        timeout=_policy.get()[0]
    for attempt in attempts():
        try:
            with _guard:_usage['calls']+=1
            response=json.load(urllib.request.urlopen(req,timeout=timeout))
            if isinstance(response,dict) and isinstance(response.get('usage'),dict):
                with _guard:_usage['tokens']+=response['usage'].get('total_tokens') or 0
            return response
        except urllib.error.HTTPError as error:
            if attempt==attempts()[-1] or error.code not in (429,500,502,503,504):raise
            time.sleep(.35)

def analysis(req):
    fingerprint=hashlib.sha256(req.data).digest()
    with singleflight(fingerprint):
        with _guard:
            if fingerprint in _cache:
                _cache.move_to_end(fingerprint)
                data,usage=deepcopy(_cache[fingerprint])
                return data,dict(usage,cached=True)
        result=fetch(req,100)
        obj=json.loads(result['choices'][0]['message']['content'])
        if not isinstance(obj,dict) or not isinstance(obj.get('features'),list):
            raise ValueError('AI trả sai cấu trúc')
        usage=result.get('usage') or {}
        summary={'input':usage.get('prompt_tokens'),'output':usage.get('completion_tokens'),'cached':False}
        if all(isinstance(f,dict) and all(isinstance(f.get(k),str) for k in ('name','source','ac','rules')) for f in obj['features']):
            with _guard:
                _cache[fingerprint]=deepcopy((obj,summary))
                if len(_cache)>8:_cache.popitem(last=False)
        return obj,summary

def message(error):
    if isinstance(error,urllib.error.HTTPError):
        return {401:'Khóa API không hợp lệ.',429:'Đã đạt giới hạn API. Thử lại sau.',400:'API từ chối dữ liệu gửi lên.'}.get(error.code,'Dịch vụ AI đang lỗi. Hãy thử lại sau.')
    if isinstance(error,(TimeoutError,OSError)):return 'Không kết nối được AI hoặc đã hết thời gian chờ.'
    if isinstance(error,ValueError) and 'OPENAI_API_KEY' in str(error):return 'Chưa cấu hình OPENAI_API_KEY.'
    return 'Phản hồi AI không hợp lệ. Dữ liệu đã nhập vẫn được giữ.'
