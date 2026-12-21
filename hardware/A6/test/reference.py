"""Summarize settled runs with paired, fresh device and reference timestamps."""
import csv,math,statistics,sys
from collections import defaultdict
def require(ok,message):
    if not ok:raise ValueError(message)
def summarize(rows,min_rise=10.):
    require(math.isfinite(min_rise) and min_rise>0,"need a positive direct heating target")
    blocks=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    seen=set()
    for index,r in enumerate(rows,2):
        key=tuple(r[k] for k in ('unit','guard','mode_s','attachment','occupancy'))
        rep=r['rep'];stage=r['stage'];uid=(r['session'],int(r['sample_id']))
        require(uid not in seen and uid[0] and key[0],f'row {index}: duplicate or missing identity')
        seen.add(uid)
        require(rep in ('1','2','3') and stage in ('idle','load','recover'),'invalid stage or repetition')
        require(key[1] in ('bare','open','divided') and key[2] in ('5','30'),'guard or mode')
        require(key[3] in ('direct','extension') and key[4] in ('empty','talk'),'location or activity')
        require(r['new_reading']=='1' and r['timing']=='ok','measurement not fresh')
        t,tr,ppm,ref,shell,room,pressure=[float(r[k]) for k in
            ('conversion_s','reference_s','ppm','reference_ppm','shell_C','ambient_C','pressure_Pa')]
        require(all(map(math.isfinite,(t,tr,ppm,ref,shell,room,pressure))),'nonfinite input')
        require(t>0 and abs(t-tr)<=2.,'misaligned reference')
        require(400<=ppm<=2000 and 400<=ref<=2000 and 70000<=pressure<=120000,'outside test interval')
        blocks[key][rep][stage].append((t,uid,ppm-ref,shell,room))
    require(blocks,'no data')
    for key,series in sorted(blocks.items()):
        require(len(series)==3,'need three repetitions')
        swing=[];recovery=[];absolute=[];shell_change=[];ends=[]
        for rep,stages in sorted(series.items()):
            require(len(stages)==3,'need idle/load/recover')
            mean=[];temp=[];finish=0
            for stage in ('idle','load','recover'):
                values=sorted(stages[stage])
                require(values[0][0]>finish and values[-1][0]-values[0][0]>=300,'order or window under 300 seconds')
                finish=values[-1][0]
                for a,b in zip(values,values[1:]):
                    dt=b[0]-a[0]
                    require(.7*int(key[2])<=dt<=1.3*int(key[2]),'cadence or data gap')
                    require(a[1][0]==b[1][0] and (b[1][1]-a[1][1])%2**32==1,'session change or dropped sequence')
                mean.append(statistics.mean(x[2] for x in values))
                temp.append(statistics.mean(x[3]-x[4] for x in values))
                absolute.extend(abs(x[2]) for x in values)
            ends.append((min(r[0] for r in stages['idle']),finish))
            swing.append(mean[1]-mean[0]);recovery.append(mean[2]-mean[0]);shell_change.append(temp[1]-temp[0])
        ordered=sorted(ends)
        require(all(b[0]>a[1] for a,b in zip(ordered,ordered[1:])),'overlapping repetitions')
        # Shell rise over ambient is the stimulus. An extension is the cool control.
        direct=key[3]=='direct'
        stimulus='control' if not direct else 'sufficient' if min(shell_change)>=min_rise else 'insufficient'
        differential=max(map(abs,swing))<=50
        result=('control' if not direct else 'inconclusive' if stimulus=='insufficient'
                else 'within_limit' if differential else 'outside_limit')
        yield [*key,*[round(x,2) for x in swing+recovery+shell_change],
               round(statistics.mean(absolute),2),round(max(absolute),2),int(differential),stimulus,result]
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input')
    ap.add_argument('--min-rise',type=float,default=10.,help='predeclare direct shell rise over ambient in K')
    args=ap.parse_args()
    with open(args.input) as f:result=list(summarize(csv.DictReader(f),args.min_rise))
    writer=csv.writer(sys.stdout)
    writer.writerow('unit guard mode_s attachment occupancy load1 load2 load3 recovery1 recovery2 recovery3 heat_K1 heat_K2 heat_K3 mean_abs_ppm max_abs_ppm within_load_target_only stimulus direct_heat_shift'.split())
    writer.writerows(result)
