"""Synthetic evidence only. Deliberately challenge timing and the bench gate."""
import io,csv
from log import capture
from reference import summarize
def read(times,packets):
    src=io.BytesIO(('\n'.join(packets)+'\n').encode())
    out=io.StringIO();capture(src,out,iter(times).__next__)
    return list(csv.DictReader(io.StringIO(out.getvalue())))
# A4 failure replay. Queued packet arrives at 125 s. Neither the gap nor repeated IDs count.
p=lambda now,seq,age=0:f'{now},725,{age},3,0,1,0,8,{seq},30'
rows=read([1,2,3,125,126,127,128],[p(1000,0),p(2000,0),p(3000,1),p(30000,2),p(126000,3),p(127000,3,1000),p(128000,4)])
assert [r['new_reading'] for r in rows]==list('0010001') and rows[3]['timing']=='gap'
assert rows[3]['conversion_s']==''
r=read([100,101,102,103],[p(2**32-1500,1),p(2**32-500,1),p(500,2),p(1500,2,1000)])
assert r[2]['new_reading']=='1' and r[3]['new_reading']=='0' and float(r[2]['conversion_s'])==102
rows=[]
for rep,off in enumerate([32,-40,51],1):
    for stage in ('idle','load','recover'):
        for j in range(11):
            n=len(rows);t=10000+30*n
            rows.append(dict(unit='u1',guard='bare',mode_s='30',attachment='direct',occupancy='empty',rep=str(rep),
                  stage=stage,session='session',sample_id=str(n),conversion_s=t,reference_s=t,timing='ok',new_reading='1',
                  ppm=800+(off if stage=='load' else 0),reference_ppm=800,shell_C=40 if stage=='load' else 26,ambient_C=22,pressure_Pa=100000))
assert list(summarize(rows))[0][-1]==0
for row in rows:
    if row['ppm']==851:row['ppm']=850
assert list(summarize(rows))[0][-1]==1
biased=[dict(r,ppm=1200) for r in rows]
assert list(summarize(biased))[0][-3:]==[400,400,1]
for bad in [rows[:-1],rows+[rows[0]],*[rows[:-1]+[dict(rows[-1],**d)] for d in
  [dict(sample_id='1'),dict(session='new'),dict(shell_C=''),dict(ambient_C='NaN'),
   dict(pressure_Pa=''),dict(timing='gap'),dict(new_reading='0'),dict(reference_s=99999)]]]:
    try:list(summarize(bad))
    except ValueError:continue
    raise AssertionError('invalid trial accepted')
print('Stale packet, wrap, deduplication, time coverage, missing metadata and +400 ppm bias challenge passed.')
