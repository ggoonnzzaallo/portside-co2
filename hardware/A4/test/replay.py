"""Synthetic regression only. Never substitute these data for bench measurements."""
import io,csv
from log import capture
from reference import summarize
src=io.BytesIO(b'30000,701,0,3,0,1,0,0\r\n31000,701,1000,3,0,1,0,0\n60000,701,0,3,0,1,0,8\n125000,0,0,4,2,0,1,0\n')
out=io.StringIO();capture(src,out)
rows=list(csv.DictReader(io.StringIO(out.getvalue())))
assert [r['new_reading'] for r in rows]==list('1010') and not rows[-1]['ppm']
rows=[dict(unit='dummy',guard='bare',mode_s='30',attachment='direct',occupancy='empty',rep=str(i),
      stage=stage,sample_id=str(j),ppm=800+(offset if stage=='load' else 0),reference_ppm=800)
      for i,offset in enumerate((32,-40,51),1) for stage in ('idle','load','recover') for j in range(10)]
assert list(summarize(rows))[0][-7:]==[32,-40,51,0,0,0,0]
for r in rows:
    if r['ppm']==851:r['ppm']=850
assert list(summarize(rows))[0][-1]==1
print('CDC deduplication, invalidation, load deltas and 50 ppm boundary passed on synthetic data.')
