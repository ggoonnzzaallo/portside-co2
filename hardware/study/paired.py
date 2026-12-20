"""Measure the board's change in bias during bracketed load tests. No fitted correction is applied."""
import csv, statistics, sys
from collections import defaultdict
from math import isfinite

def analyze(samples):
    by_cycle=defaultdict(lambda: defaultdict(list))
    for r in samples:
        stage=r['stage']
        if stage not in ('before','hot','after'): raise ValueError('Use before, hot, after')
        vals=[float(r[k]) for k in ('seconds','package_C','ambient_C','dut_ppm','reference_ppm')]
        if not all(map(isfinite,vals)): raise ValueError('Invalid sample')
        t,s,a,d,ref=vals
        by_cycle[r['cycle']][stage].append((t,s-a,d-ref))
    if not by_cycle: raise ValueError('No test data')
    for cycle,stages in by_cycle.items():
        windows=[]
        for key in ('before','hot','after'):
            rows=stages[key]
            if len(rows)<5: raise ValueError('Supply at least five equilibrated samples per window')
            windows.append(tuple(map(statistics.mean,zip(*rows))))
        b,h,a=windows
        if not b[0]<h[0]<a[0]: raise ValueError('Use elapsed seconds from the same time base')
        f=(h[0]-b[0])/(a[0]-b[0])
        dt,bias=(h[j]-((1-f)*b[j]+f*a[j]) for j in (1,2))
        yield cycle,round(dt,3),round(bias,2),round(a[2]-b[2],2),round(bias/dt,2) if abs(dt)>=.5 else 'weak excitation'

if __name__=='__main__':
    with open(sys.argv[1],newline='') as f:
        out=csv.writer(sys.stdout)
        out.writerow(['cycle','excess_heating_K','change_in_bias_ppm','after_minus_before_ppm','apparent_ppm_per_K'])
        out.writerows(analyze(csv.DictReader(f)))
