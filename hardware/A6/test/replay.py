"""Synthetic challenges. Each live session needs a response sent after the challenge."""
import io,csv
from log import capture
from reference import summarize
def read(events):
    sent=[]; clock=iter([(t,10000+t) for t,frame in events])
    def send(b):sent.append(b);return len(b)
    out=io.StringIO()
    capture([f.encode()+b'\n' for t,f in events],out,clock.__next__,send,iter(range(1,5000)).__next__)
    assert sent[0]==b'!00000001\n'
    return list(csv.DictReader(io.StringIO(out.getvalue())))
def p(now,seq,age=0,e=1):
    return f'{now%2**32},725,{age},3,0,1,0,8,{seq%2**32},30,{e}'
def run(rate=1,stall=False,jitter=0):
    events=[(-.02,p(2**32-20,0,e=0))]
    for i in range(1801):
        now=i/rate+(120 if stall and i>=20 else 0)+(jitter*((i*13)%11-5) if i else 0)
        events.append((now,p(i*1000,1+i//30,i%30*1000)))
    return read(events)
for rate in (1.016,1.008,1,.998,.9975,.996,.992,.983):
    for jitter in (0,.004):
        rows=run(rate,jitter=jitter)
        used=[r for r in rows if r['new_reading']=='1']
        assert len(used)==60,(rate,len(used),jitter)
        assert max(abs(float(r['conversion_s'])-10000-int(r['uptime_ms'])/rate/1000) for r in used)<.08
    print(f'Clock {(rate-1)*100:+.2f}%, 60/60 conversions with and without jitter')
q=run(stall=True)
assert q[31]['new_reading']=='0' and not any(r['conversion_s'] for r in q[21:])
# New challenge required on gap. A prompt echo and two clean intervals restore use.
r=read([(-.02,p(0,0,e=0)),(0,p(1000,0)),(1,p(2000,0)),(2,p(3000,1)),
        (125,p(30000,2)),(125.02,p(126000,3,e=2)),(126,p(127000,3,1000,2)),(127,p(128000,4,e=2))])
assert [x['new_reading'] for x in r]==list('00010001') and r[4]['timing']=='gap'
r=read([(-.02,p(0,0,e=0)),(0,p(-1500,-1)),(1,p(-500,-1)),(2,p(500,0)),(3,p(1500,0,1000)),(4,p(2500,2))])
assert r[3]['new_reading']=='1' and r[4]['new_reading']=='0' and r[5]['timing']=='missing'
assert abs(float(r[3]['conversion_s'])-10002)<.02
assert not any(r['new_reading']=='1' for r in read([(i,p(i*1000,i,e=0)) for i in range(40)]))

rows=[]
for rep,off in enumerate([32,-40,51],1):
    for stage in ('idle','load','recover'):
        for j in range(11):
            n=len(rows);t=10000+30*n
            rows.append(dict(unit='u1',guard='bare',mode_s='30',attachment='direct',occupancy='empty',rep=str(rep),
                  stage=stage,session='session',sample_id=str(n),conversion_s=t,reference_s=t,timing='ok',new_reading='1',
                  ppm=800+(off if stage=='load' else 0),reference_ppm=800,shell_C=40 if stage=='load' else 26,ambient_C=22,pressure_Pa=100000))
assert list(summarize(rows))[0][-1]=='outside_limit'
for row in rows:
    if row['ppm']==851:row['ppm']=850
assert list(summarize(rows))[0][-1]=='within_limit'
biased=[dict(r,ppm=1200) for r in rows]
assert list(summarize(biased))[0][-5:-2]==[400,400,1]
for bad in [rows[:-1],rows+[rows[0]],*[rows[:-1]+[dict(rows[-1],**d)] for d in
  [dict(sample_id='1'),dict(session='new'),dict(shell_C=''),dict(ambient_C='NaN'),
   dict(pressure_Pa=''),dict(timing='gap'),dict(new_reading='0'),dict(reference_s=99999)]]]:
    try:list(summarize(bad))
    except ValueError:continue
    raise AssertionError('invalid trial accepted')
print('Stale packet, wrap, deduplication, time coverage, missing metadata and +400 ppm bias challenge passed.')

for step in (-2,0,9.9,10,14):
    case=[dict(r,shell_C=26+(step if r['stage']=='load' else 0)) for r in rows]
    assert list(summarize(case))[0][-1]==('inconclusive' if step<10 else 'within_limit')
    assert list(summarize([dict(r,attachment='extension') for r in case]))[0][-1]=='control'
print('Direct stimulus and extension control tests passed.')
