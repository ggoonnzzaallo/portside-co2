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
def capture(stream,output,clock=time.time):
    """Anchor awake uptime to host receipt. Quarantine first packets after any gap.
    Never count a conversion observed during quarantine as new on a repeat."""
    w=csv.writer(output,lineterminator='\n')
    w.writerow('received_s session sample_id conversion_s timing uptime_ms ppm age_ms phase error in_range retries led_mask mode_s new_reading'.split())
    prev=last_id=None
    session=uuid.uuid4().hex
    run=0
    for line in stream:
        when=clock()
        try:
            now,ppm,age,state,err,spec,retry,led,seq,period=map(int,line.strip().split(b','))
            if period not in (5,30) or not 0<=now<2**32 or not 0<=seq<2**32:raise ValueError
            if not (0<=state<=5 and 0<=err<=4 and spec in (0,1) and 0<=retry<=2 and led in (0,8,16,32)):raise ValueError
        except ValueError:
            w.writerow([f'{when:.3f}',session,'','','malformed']+['']*9+[0])
            prev=None
            continue
        if prev is not None:
            delta=((now-prev[0])&0xffffffff)/1000
            elapsed=when-prev[1]
        gap=prev is None or not (0<delta<=2.5 and 0<elapsed<=2.5 and abs(elapsed-delta)<.4) or period!=prev[2]
        if gap:
            session=uuid.uuid4().hex
            run=0
            anchor=when
            span=0.
            last_id=seq
            timing='gap'
        else:
            span+=delta
            # Slowly absorb oscillator drift. A late packet cannot advance time.
            anchor=min(anchor+.002*delta,when-span)
            run+=1
            timing='ok' if run>=2 and when-(anchor+span)<.4 else 'sync'
        prev=(now,when,period)
        valid=state==3 and err==0 and 0<ppm<=40000 and 0<=age<(12000 if period==5 else 65000)
        if valid and seq!=last_id and ((seq-last_id)&0xffffffff)!=1:
            timing='missing'
        usable=valid and timing=='ok' and age<=1500 and span>=age/1000
        new=usable and seq!=last_id
        if valid:last_id=seq
        w.writerow([f'{when:.3f}',session,seq,f'{anchor+span-age/1000:.3f}' if usable else '',
                    timing,now,ppm if valid else '',age if valid else '',state,err,spec,retry,led,period,int(new)])
        output.flush()
if __name__=='__main__':
    with serial(sys.argv[1]) as stream:
        try:capture(stream,sys.stdout)
        except KeyboardInterrupt:pass
