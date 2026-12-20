"""Evaluate triplicate idle/load/recovery runs. Input rows are settled, paired conversions.
Balanced group keys prevent mixing units, operating mode, geometry or occupant."""
import csv,statistics,sys
from collections import defaultdict
def summarize(rows):
    blocks=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    seen=set()
    for r in rows:
        key=(r['unit'],r['guard'],r['mode_s'],r['attachment'],r['occupancy'])
        rep=r['rep'];stage=r['stage'];uid=key+(rep,stage,r['sample_id'])
        assert uid not in seen and rep in ('1','2','3') and stage in ('idle','load','recover')
        seen.add(uid)
        assert key[1] in ('bare','open','divided') and key[2] in ('5','30')
        assert key[3] in ('direct','extension') and key[4] in ('empty','talk')
        ppm,ref=float(r['ppm']),float(r['reference_ppm'])
        assert 400<=ppm<=2000 and 400<=ref<=2000
        blocks[key][rep][stage].append(ppm-ref)
    assert blocks,'no paired measurements'
    for key,series in sorted(blocks.items()):
        assert len(series)==3,(key,'need three repetitions')
        swing=[];rec=[]
        for rep,stages in sorted(series.items()):
            assert len(stages)==3 and all(len(v)>=300//int(key[2]) for v in stages.values()),(key,rep,'need 5 min per stage')
            baseline=statistics.mean(stages['idle'])
            swing.append(statistics.mean(stages['load'])-baseline)
            rec.append(statistics.mean(stages['recover'])-baseline)
        yield [*key,*[round(x,2) for x in swing+rec],int(max(map(abs,swing))<=50)]
if __name__=='__main__':
    writer=csv.writer(sys.stdout)
    writer.writerow('unit guard mode_s attachment occupancy delta1 delta2 delta3 recovery1 recovery2 recovery3 within_load_target'.split())
    with open(sys.argv[1]) as f:writer.writerows(summarize(csv.DictReader(f)))
