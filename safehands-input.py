#!/usr/bin/env python3
"""SafeHands host I/O. Only the sibling Blood executable supplies policy."""
import base64
import fcntl
import json
import os
from pathlib import Path
import secrets
import select
import struct
import subprocess
import sys
import time

os.umask(0o077)
ROOT = Path.home() / '.safehands'
STOP = ROOT / 'STOP'
LOG = ROOT / 'audit.log'
PENDING = ROOT / 'pending'
BINARY = Path(__file__).with_name('safehands')
FRAME = Path(os.getenv('SAFEHANDS_FRAME', '/tmp/screen-frames/screen0.jpg'))
FIELDS = {'click': 'x y', 'drag': 'x1 y1 x2 y2', 'scroll': 'x y amount',
          'type': 'text', 'key': 'text', 'look': ''}
deadline = float('inf')


def dump(obj):
    return json.dumps(obj, separators=(',', ':'), allow_nan=False)


def audit(event, **data):
    with LOG.open('a') as f:
        f.write(dump(dict(time=time.time(), event=event, **data)) + '\n')


def guard():
    if STOP.exists() or time.monotonic() >= deadline:
        raise RuntimeError('STOPPED or time limit reached')


def profile():
    rows = subprocess.check_output([BINARY, 'profile'], text=True)
    return dict(row.split('=') for row in rows.splitlines())


def capture():
    guard()
    for _ in range(10):
        try:
            if time.time() - FRAME.stat().st_mtime > 15:
                raise RuntimeError('stale screen feed')
            raw = FRAME.read_bytes()
            if raw.startswith(b'\xff\xd8') and raw.endswith(b'\xff\xd9'):
                return raw
        except FileNotFoundError:
            pass
        time.sleep(.05)
    raise RuntimeError('missing or incomplete JPEG screen feed')


def dimensions(raw):
    i = 2
    while i + 9 < len(raw) and raw[i] == 255:
        if raw[i+1] in (192, 193, 194):
            h, w = struct.unpack_from('>HH', raw, i+5)
            return w, h
        i += 2 + int.from_bytes(raw[i+2:i+4], 'big')
    raise ValueError('invalid JPEG dimensions')


def validate(a):
    name = a['action']
    fields = FIELDS[name].split()
    if set(a) - {'action', 'why'} != set(fields):
        raise ValueError(f'expected {name} {FIELDS[name]}')
    for field in fields:
        v = a[field]
        if field == 'text':
            if not isinstance(v, str) or not 0 < len(v) <= 1024 or not v.isprintable():
                raise ValueError('invalid text')
        elif type(v) is not int or (field == 'amount' and not 1 <= abs(v) <= 20):
            raise ValueError('invalid coordinate or amount')
    if 'x' in fields or 'x1' in fields:
        w, h = dimensions(capture())
        for x, y in [('x','y'), ('x1','y1'), ('x2','y2')]:
            if x in a and not (0 <= a[x] < w and 0 <= a[y] < h):
                raise ValueError('outside screen')
    return [a[k] for k in fields]


UI_SET_EVBIT=0x40045564; UI_SET_KEYBIT=0x40045565; UI_SET_ABSBIT=0x40045567; UI_SET_RELBIT=0x40045566
UI_DEV_CREATE=0x5501; UI_DEV_DESTROY=0x5502
EV_SYN,EV_KEY,EV_REL,EV_ABS=0,1,2,3
ABS_X,ABS_Y=0,1; REL_WHEEL=8; REL_X=0; REL_Y=1; BTN_LEFT=0x110
KEYS={'a':30,'b':48,'c':46,'d':32,'e':18,'f':33,'g':34,'h':35,'i':23,'j':36,'k':37,'l':38,'m':50,'n':49,'o':24,'p':25,'q':16,'r':19,'s':31,'t':20,'u':22,'v':47,'w':17,'x':45,'y':21,'z':44,'0':11,'1':2,'2':3,'3':4,'4':5,'5':6,'6':7,'7':8,'8':9,'9':10,' ':57,'enter':28,'tab':15,'esc':1,'backspace':14,'.':52,',':51,'-':12,'/':53}
KEYS.update(ctrl=29, alt=56, shift=42, left=105, right=106, up=103, down=108,
            space=57, home=102, end=107, pageup=104, pagedown=109)
KEYS.update(dict(zip("=[];'\x60\\", (13,26,27,39,40,41,43))))
SHIFT = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ!@#$%^&*()_+{}:"~|<>?',
                 "abcdefghijklmnopqrstuvwxyz1234567890-=[];'\x60\\,./"))


def linux(name, args):
    strokes = []
    if name == 'key':
        parts = args[0].lower().split('+')
        if not set(parts[:-1]) <= {'ctrl', 'alt', 'shift'}:
            raise ValueError('invalid modifier')
        strokes = [[KEYS[k] for k in parts]]
    if name == 'type':
        strokes = [[42, KEYS[SHIFT[c]]] if c in SHIFT else [KEYS[c]] for c in args[0]]
    width, height, dx, dy = map(int, os.getenv('SAFEHANDS_LAYOUT', '4480,1440,0,210').split(','))
    fd = os.open('/dev/uinput', os.O_WRONLY | os.O_NONBLOCK)

    def emit(t,c,v):
        os.write(fd,struct.pack('llHHi',0,0,t,c,v))

    def sync():
        emit(EV_SYN,0,0)

    def key(code,down):
        emit(EV_KEY,code,down)
        sync()
        time.sleep(.02)

    def move(x,y):
        guard()
        emit(EV_ABS,ABS_X,x+dx)
        emit(EV_ABS,ABS_Y,y+dy)
        sync()
        time.sleep(.025)

    try:
        for ev in (EV_KEY,EV_ABS,EV_REL):
            fcntl.ioctl(fd,UI_SET_EVBIT,ev)
        for code in set(KEYS.values()) | {BTN_LEFT}:
            fcntl.ioctl(fd,UI_SET_KEYBIT,code)
        if name == "wheel":
            for axis in (REL_X, REL_Y):
                fcntl.ioctl(fd,UI_SET_RELBIT,axis)
        for axis in (ABS_X,ABS_Y):
            fcntl.ioctl(fd,UI_SET_ABSBIT,axis)
        # REL_X/Y would make libinput classify this as a relative mouse.
        fcntl.ioctl(fd,UI_SET_RELBIT,REL_WHEEL)
        dev = struct.pack('80sHHHHI', b'safehands-input',3,1,1,1,0)
        os.write(fd,dev + struct.pack('2i',width-1,height-1) + bytes(1024-8))
        fcntl.ioctl(fd,UI_DEV_CREATE)
        time.sleep(.30)
        for stroke in strokes:
            guard()
            for code in stroke:
                key(code,1)
            for code in reversed(stroke):
                key(code,0)
        if name == "wheel":
            guard()
            emit(EV_REL,REL_WHEEL,args[2])
            sync()
        if name in ('click','drag','scroll'):
            x,y = args[:2]
            move(x,y)
            time.sleep(.1)
            guard()
            if name == "scroll":
                linux("wheel",args)
            else:
                key(BTN_LEFT,1)
                try:
                    if name == 'drag':
                        for i in range(1,13):
                            move(x+(args[2]-x)*i//12, y+(args[3]-y)*i//12)
                finally:
                    key(BTN_LEFT,0)
        time.sleep(.12)
    finally:
        os.close(fd)


def perform(a, remote=False, approved=False, gate=False):
    name = a['action']
    decision = profile().get(name, 'deny')
    audit('decision', action=a, decision=decision)
    guard()
    if decision == 'deny':
        return 'DENY ' + name
    if not gate:
        args = validate(a)
    if decision == 'ask' and not approved:
        if remote:
            token = secrets.token_hex(16)
            (PENDING/token).write_text(dump(a))
            audit('pending', id=token, action=a)
            return 'ASK ' + token
        print('Agent requests', dump(a), 'Allow? [y/N]', flush=True)
        until = time.monotonic()+30
        while time.monotonic() < until:
            guard()
            if select.select([sys.stdin],[],[],.1)[0]:
                approved = sys.stdin.readline().strip().lower() in ('y','yes')
                break
        audit('approval', action=a, approved=approved)
        if not approved:
            return 'REFUSED'
        return perform(a, approved=True, gate=gate)
    guard()
    if gate:
        return ('APPROVED ' if approved else 'ALLOW ') + name
    if name == 'look':
        return capture()
    linux(name,args)
    audit('done', action=a)
    return 'DONE ' + name


def approval(token, op):
    if len(token)!=32 or any(c not in '0123456789abcdef' for c in token):
        raise ValueError('invalid id')
    path = PENDING/token
    result = path.with_suffix('.result')
    if result.exists():
        return result.read_text()
    if op == 'status' and path.exists() and time.time()-path.stat().st_mtime < 120:
        return 'ASK ' + token
    claimed = path.with_suffix('.claimed')
    path.rename(claimed)
    a = json.loads(claimed.read_text())
    audit('approval', id=token, action=a, op=op)
    reply = 'REFUSED'
    try:
        if op == 'approve' and time.time()-claimed.stat().st_mtime < 120:
            reply = perform(a, approved=True)
        return reply
    finally:
        result.write_text(reply)


def cli(cmd='', *args):
    if cmd == 'stop':
        STOP.touch()
        audit(cmd)
        return 'kill switch ON'
    if cmd == 'resume':
        STOP.unlink(missing_ok=True)
        audit(cmd)
        return 'kill switch OFF'
    if cmd == 'audit':
        return LOG.read_text() if LOG.exists() else ''
    if cmd == 'check':
        decision = profile().get(args[0], 'deny')
        audit(cmd, action=args[0], decision=decision)
        return decision
    if cmd in ('approve','deny','status'):
        return approval(args[0],cmd)
    if cmd == 'gate':
        return perform(dict(action=args[0],target=' '.join(args[1:])),gate=True)
    if cmd == 'do':
        name,*values = args
        fields = FIELDS.get(name,'').split()
        if len(values)!=len(fields):
            raise ValueError('wrong number of arguments')
        return perform(dict(action=name, **{k:v if k=='text' else int(v)
                                           for k,v in zip(fields,values)}))
    if cmd == 'look':
        raw = perform(dict(action='look'))
        if isinstance(raw,str):
            return raw
        path = Path(args[0]) if args else ROOT/'screen.jpg'
        if ROOT.resolve() in path.resolve().parents and path != ROOT/'screen.jpg':
            raise ValueError('protected path')
        path.write_bytes(raw)
        return f'{dimensions(raw)} {path}'
    if cmd == 'mcp':
        serve()
        return ''
    return 'safehands check | gate | do | look | audit | stop | resume | profile | approve | deny | status | mcp'


def content(value):
    if isinstance(value,bytes):
        w,h = dimensions(value)
        return [{'type':'text','text':f'{w}x{h}'},
                {'type':'image','mimeType':'image/jpeg','data':base64.b64encode(value).decode()}]
    return [{'type':'text','text':value}]


def tool(name,a):
    if name == 'safehands_check':
        return cli('check',a['action'])
    if name == 'safehands_status':
        return cli('status',a['id'])
    if name == 'safehands_look':
        return perform(dict(action='look'),remote=True)
    if name == 'safehands_do':
        return perform(a,remote=True)
    if name == 'safehands_audit':
        return cli('audit')
    raise ValueError('unknown tool')


def schemas():
    fields = dict.fromkeys('x y x1 y1 x2 y2 amount'.split(),'integer')
    fields.update(action='string',text='string')
    for name, props, required in [('do',fields,['action']),('check',{'action':'string'},['action']),
                                  ('status',{'id':'string'},['id']),('look',{},[]),('audit',{},[])]:
        yield dict(name='safehands_'+name,inputSchema=dict(type='object',required=required,
                   properties={k:dict(type=v) for k,v in props.items()},additionalProperties=False))


def serve():
    for line in sys.stdin:
        response = dict(jsonrpc='2.0',id=None)
        code = -32700
        try:
            r = json.loads(line)
            code = -32600
            if not isinstance(r,dict) or r.get('jsonrpc')!='2.0' or not isinstance(r.get('method'),str):
                raise ValueError('invalid request')
            if 'id' not in r:
                continue
            response['id'] = r['id']
            method = r['method']
            if method == 'initialize':
                result = dict(protocolVersion='2024-11-05',capabilities=dict(tools={}),
                              serverInfo=dict(name='safehands',version='0.3.0'))
            elif method == 'ping':
                result = {}
            elif method == 'tools/list':
                result = dict(tools=list(schemas()))
            elif method == 'tools/call':
                code = -32602
                p = r['params']
                result = dict(content=content(tool(p['name'],p.get('arguments',{}))))
            else:
                code = -32601
                raise ValueError('method not found')
            response['result'] = result
        except Exception as exc:
            audit('error', error=str(exc))
            response['error'] = dict(code=code,message=str(exc))
        print(dump(response),flush=True)


if __name__ == '__main__':
    ROOT.mkdir(exist_ok=True,mode=0o700)
    PENDING.mkdir(exist_ok=True)
    try:
        value = cli(*sys.argv[2:])
        if value:
            print(value)
    except Exception as exc:
        audit('error',error=str(exc))
        sys.exit('ERROR '+str(exc))
