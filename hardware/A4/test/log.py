"""Capture Portside CDC telemetry. Native POSIX serial or stdin, no extra packages."""
import csv, os, sys, termios, tty, time, contextlib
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
def capture(stream,output):
    w=csv.writer(output,lineterminator='\n')
    w.writerow('unix_s uptime_ms ppm age_ms phase error in_range retries led_mask new_reading'.split())
    last=None
    for line in stream:
        try:
            now,ppm,age,state,err,spec,retry,led=map(int,line.strip().split(b','))
        except ValueError:continue
        valid=state==3 and err==0 and 0<ppm<=40000 and 0<=age<65000
        stamp=(now-age)&0xffffffff if valid else None
        w.writerow([f'{time.time():.3f}',now,ppm if valid else '',age if valid else '',
                    state,err,spec,retry,led,int(valid and stamp!=last)])
        last=stamp;output.flush()
if __name__=='__main__':
    with serial(sys.argv[1]) as stream:
        try:capture(stream,sys.stdout)
        except KeyboardInterrupt:pass
