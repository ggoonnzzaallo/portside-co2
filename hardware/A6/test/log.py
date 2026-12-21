"""Capture Portside CDC telemetry. Native POSIX serial or stdin, no extra packages."""
import csv, os, sys, termios, tty, time, contextlib, uuid
@contextlib.contextmanager
def serial(name):
    if name=='-':
        yield sys.stdin.buffer
        return
    with os.fdopen(os.open(name,os.O_RDWR|os.O_NOCTTY),'r+b',buffering=0) as f:
        original=termios.tcgetattr(f)
        try:
            tty.setraw(f)
            settings=termios.tcgetattr(f)
            settings[4]=settings[5]=termios.B115200
            termios.tcsetattr(f,termios.TCSANOW,settings)
            yield f
        finally:
            try:termios.tcsetattr(f,termios.TCSANOW,original)
            except (OSError,termios.error):pass
from collections import deque
from statistics import median

def slope(samples):
    # Robust two-half estimate over the latest minute. Bounded history avoids
    # cumulative skew. Short windows fall back to host time with a unit slope.
    if len(samples)<8 or samples[-1][0]-samples[0][0]<6:return 1.
    half=len(samples)//2
    estimates=[(samples[i+half][1]-samples[i][1])/(samples[i+half][0]-samples[i][0])
               for i in range(half) if samples[i+half][0]-samples[i][0]>2]
    return min(1.03,max(.97,median(estimates))) if estimates else 1.

def capture(stream,output,clock=None,send=None,token=None):
    """Start and resume only after a fresh device echo. Stdin is diagnostic only.
    For deterministic replays clock returns monotonic and Unix time together."""
    clock=clock or (lambda:(time.monotonic(),time.time()))
    token=token or (lambda:int(uuid.uuid4().hex[:8],16) or 1)
    w=csv.writer(output,lineterminator='\n')
    w.writerow('received_s session sample_id conversion_s timing uptime_ms ppm age_ms phase error in_range retries led_mask mode_s new_reading echo'.split())
    prev=last_id=pending=active=None
    history=deque(maxlen=65)
    started=span=0.
    session=uuid.uuid4().hex
    for line in stream:
        mono,when=clock()
        try:
            now,ppm,age,state,err,spec,retry,led,seq,period,echo=map(int,line.strip().split(b','))
            if period not in (5,30) or any(v<0 or v>=2**32 for v in (now,seq,echo)):raise ValueError
            if not (0<=state<=5 and 0<=err<=4 and spec in (0,1) and 0<=retry<=2 and led in (0,8,16,32)):raise ValueError
        except ValueError:
            w.writerow([f'{when:.3f}',session,'','','malformed']+['']*9+[0,''])
            prev=active=pending=None
            continue
        valid=state==3 and err==0 and 0<ppm<=40000 and 0<=age<(12000 if period==5 else 65000)
        timing='sync'
        conversion=''
        new=False
        if active is not None:
            delta=((now-prev[0])&0xffffffff)/1000
            elapsed=mono-prev[1]
            gap=not(0<delta<=2.5 and 0<elapsed<=2.5 and abs(elapsed-delta)<.4) or (
                abs((when-prev[2])-elapsed)>.25 or period!=prev[3] or echo!=active)
            if not gap:
                span+=delta
                rate=slope(history)
                expected=median(h+rate*(span-t) for t,h in history)
                gap=abs(mono-expected)>.35
            if gap:
                active=pending=None
                timing='gap'
            else:
                history.append((span,mono))
                timing='ok' if len(history)>=3 else 'sync'
                if valid and seq!=last_id and ((seq-last_id)&0xffffffff)!=1:timing='missing'
                if valid and timing=='ok' and age<=1500 and span>=age/1000:
                    conversion=f'{when+min(0,expected-mono)-age*rate/1000:.3f}'
                    new=seq!=last_id
                if valid:last_id=seq
        if active is None:
            if pending is not None and echo==pending and 0<=mono-started<=.35:
                active,pending=pending,None
                history.clear();span=0.
                history.append((0.,(started+mono)/2))
                last_id=seq
                timing='sync'
            elif pending is None or mono-started>.35:
                session=uuid.uuid4().hex
                if send is not None:
                    pending=token()
                    if pending==echo or not pending:pending=echo%0xffffffff+1
                    started=mono
                    buf=f'!{pending:08x}\n'.encode()
                    if send(buf)!=len(buf):raise IOError('incomplete sync request')
                if timing!='gap':timing='await_echo'
        prev=(now,mono,when,period)
        w.writerow([f'{when:.3f}',session,seq,conversion,timing,now,ppm if valid else '',
                    age if valid else '',state,err,spec,retry,led,period,int(new),echo])
        output.flush()
if __name__=='__main__':
    with serial(sys.argv[1]) as stream:
        try:capture(stream,sys.stdout,send=None if sys.argv[1]=='-' else stream.write)
        except KeyboardInterrupt:pass
