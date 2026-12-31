#!/usr/bin/env python3
import os,struct,sys,time,fcntl
# uinput absolute mouse + keyboard, no deps
UI_SET_EVBIT=0x40045564; UI_SET_KEYBIT=0x40045565; UI_SET_ABSBIT=0x40045567; UI_SET_RELBIT=0x40045566
UI_DEV_CREATE=0x5501; UI_DEV_DESTROY=0x5502
EV_SYN,EV_KEY,EV_ABS=0,1,3
ABS_X,ABS_Y=0,1; BTN_LEFT=0x110
fd=os.open('/dev/uinput',os.O_WRONLY|os.O_NONBLOCK)
for ev in (EV_KEY,EV_ABS): fcntl.ioctl(fd,UI_SET_EVBIT,ev)
fcntl.ioctl(fd,UI_SET_KEYBIT,BTN_LEFT)
for a in (ABS_X,ABS_Y): fcntl.ioctl(fd,UI_SET_ABSBIT,a)
# uinput_user_dev: name 80, id 4*2, ff 4, absmax/min/fuzz/flat 64*4 each
name=b'safehands-input'.ljust(80,b'\0')
dev=name+struct.pack('HHHHI',3,1,1,1,0)
absmax=[0]*64; absmin=[0]*64; absfuzz=[0]*64; absflat=[0]*64
absmax[ABS_X]=2560; absmax[ABS_Y]=1440
dev+=struct.pack('64i',*absmax)+struct.pack('64i',*absmin)+struct.pack('64i',*absfuzz)+struct.pack('64i',*absflat)
os.write(fd,dev); fcntl.ioctl(fd,UI_DEV_CREATE); time.sleep(0.3)
def emit(t,c,v):
    os.write(fd,struct.pack('llHHi',0,0,t,c,v))
def syn(): emit(EV_SYN,0,0)
cmd=sys.argv[1]
if cmd=='move':
    x,y=int(sys.argv[2]),int(sys.argv[3]); emit(EV_ABS,ABS_X,x); emit(EV_ABS,ABS_Y,y); syn()
elif cmd=='click':
    x,y=int(sys.argv[2]),int(sys.argv[3]); emit(EV_ABS,ABS_X,x); emit(EV_ABS,ABS_Y,y); syn(); time.sleep(0.15)
    emit(EV_KEY,BTN_LEFT,1); syn(); time.sleep(0.08); emit(EV_KEY,BTN_LEFT,0); syn()
time.sleep(0.2); fcntl.ioctl(fd,UI_DEV_DESTROY); os.close(fd)
print('done',cmd)
