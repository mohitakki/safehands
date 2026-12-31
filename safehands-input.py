#!/usr/bin/env python3
import os,struct,sys,time,fcntl
UI_SET_EVBIT=0x40045564; UI_SET_KEYBIT=0x40045565; UI_SET_ABSBIT=0x40045567; UI_SET_RELBIT=0x40045566
UI_DEV_CREATE=0x5501; UI_DEV_DESTROY=0x5502
EV_SYN,EV_KEY,EV_REL,EV_ABS=0,1,2,3
ABS_X,ABS_Y=0,1; REL_WHEEL=8; REL_X=0; REL_Y=1; BTN_LEFT=0x110
KEYS={'a':30,'b':48,'c':46,'d':32,'e':18,'f':33,'g':34,'h':35,'i':23,'j':36,'k':37,'l':38,'m':50,'n':49,'o':24,'p':25,'q':16,'r':19,'s':31,'t':20,'u':22,'v':47,'w':17,'x':45,'y':21,'z':44,'0':11,'1':2,'2':3,'3':4,'4':5,'5':6,'6':7,'7':8,'8':9,'9':10,' ':57,'enter':28,'tab':15,'esc':1,'backspace':14,'.':52,',':51,'-':12,'/':53}
SHIFT={c:c.upper() for c in 'abcdefghijklmnopqrstuvwxyz'}
fd=os.open('/dev/uinput',os.O_WRONLY|os.O_NONBLOCK)
for ev in (EV_KEY,EV_ABS,EV_REL): fcntl.ioctl(fd,UI_SET_EVBIT,ev)
fcntl.ioctl(fd,UI_SET_KEYBIT,BTN_LEFT)
for k in set(KEYS.values())|{42}: fcntl.ioctl(fd,UI_SET_KEYBIT,k)
for a in (ABS_X,ABS_Y): fcntl.ioctl(fd,UI_SET_ABSBIT,a)
fcntl.ioctl(fd,UI_SET_RELBIT,REL_WHEEL)
for a in (REL_X,REL_Y): fcntl.ioctl(fd,UI_SET_RELBIT,a)
name=b'safehands-input'.ljust(80,b'\0')
dev=name+struct.pack('HHHHI',3,1,1,1,0)
absmax=[0]*64; absmax[ABS_X]=4480; absmax[ABS_Y]=1440
dev+=struct.pack('64i',*absmax)+struct.pack('64i',*([0]*64))*3
os.write(fd,dev); fcntl.ioctl(fd,UI_DEV_CREATE); time.sleep(0.3)
def emit(t,c,v): os.write(fd,struct.pack('llHHi',0,0,t,c,v))
def syn(): emit(EV_SYN,0,0)
def move(x,y): emit(EV_ABS,ABS_X,x); emit(EV_ABS,ABS_Y,y); syn()
def press(code):
    emit(EV_KEY,code,1); syn(); time.sleep(0.03); emit(EV_KEY,code,0); syn(); time.sleep(0.03)
cmd=sys.argv[1]
if cmd=='move': move(int(sys.argv[2]),int(sys.argv[3]))
elif cmd=='click':
    move(int(sys.argv[2]),int(sys.argv[3])); time.sleep(0.15); press(BTN_LEFT)
elif cmd=='drag':
    x1,y1,x2,y2=map(int,sys.argv[2:6]); move(x1,y1); time.sleep(0.15)
    emit(EV_KEY,BTN_LEFT,1); syn()
    for i in range(1,11): move(x1+(x2-x1)*i//10,y1+(y2-y1)*i//10); time.sleep(0.03)
    emit(EV_KEY,BTN_LEFT,0); syn()
elif cmd=='scroll':
    move(int(sys.argv[2]),int(sys.argv[3])); emit(EV_REL,REL_WHEEL,int(sys.argv[4])); syn()
elif cmd=='type':
    for ch in ' '.join(sys.argv[2:]):
        if ch.isupper(): emit(EV_KEY,42,1); syn(); press(KEYS[ch.lower()]); emit(EV_KEY,42,0); syn()
        elif ch in KEYS: press(KEYS[ch])
elif cmd=='relclick':
    # go to top-left corner then relative to Acer coords (Acer at x0,y210 in desktop)
    for _ in range(30): emit(EV_REL,REL_X,-200); emit(EV_REL,REL_Y,-200); syn()
    time.sleep(0.2)
    tx,ty=int(sys.argv[2]),int(sys.argv[3])+210
    emit(EV_REL,REL_X,tx); emit(EV_REL,REL_Y,ty); syn(); time.sleep(0.2); press(BTN_LEFT)
elif cmd=='key':
    k=sys.argv[2].lower()
    if '+' in k:
        a,b=k.split('+'); code={'ctrl':29,'alt':56,'shift':42}[a]
        emit(EV_KEY,code,1); syn(); press(KEYS[b]); emit(EV_KEY,code,0); syn()
    else: press(KEYS[k])
time.sleep(0.2); fcntl.ioctl(fd,UI_DEV_DESTROY); os.close(fd)
print('done',cmd)
