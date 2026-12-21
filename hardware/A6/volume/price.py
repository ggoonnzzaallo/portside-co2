"""USD factory scenarios. A draft price is not a release to manufacture."""
import argparse,csv
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path
def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--finish',type=D,default=D('1'),help='USD per attempted board for finish and test')
    ap.add_argument('--yield-rate',type=D,default=D('.98'))
    ap.add_argument('--target',type=D,default=D('20'))
    ap.add_argument('--extra',type=D,default=D('0'),help='Unpriced charges in USD for each entire lot')
    ap.add_argument('--sensor',type=D,help='Optional USD per sensor, assuming one charged per board')
    a=ap.parse_args()
    assert 0<a.yield_rate<=1 and a.finish>=0 and a.target>0 and a.extra>=0
    assert a.sensor is None or a.sensor>=0
    with Path(__file__).with_name('quotes.csv').open() as f:
        data={r.pop('variant'):{k:D(v) for k,v in r.items()} for r in csv.DictReader(f)}
    for k,r in data.items():
        subtotal=sum(r[i] for i in 'pcb setup stencil components feeders smt placement_review fixture xray small_board packaging'.split())
        assert abs(subtotal-r['portal_total'])<=D('.02'),(k,subtotal,r['portal_total'])
    assert data['shared_100']['components']==data['automatic_100']['components']
    # Each scenario changes a single source quote. No vendor discount is assumed.
    data['pilot_standard_est']={**data['pilot_premium'],'portal_total':data['pilot_premium']['portal_total']-D('63.50')+D('26.25')}
    data['shared_cut_stress']={**data['shared_100'],'depanel':data['automatic_100']['depanel']}
    data['shared_cut_jig_stress']={**data['shared_cut_stress'],'portal_total':data['shared_cut_stress']['portal_total']+D('24.81')}
    print('case                       lot USD    PCBA    good USD    lot margin    min pass    max sensor')
    for label,r in data.items():
        n=r['starts']
        cost=r['portal_total']+r['custom_paste']+r['depanel']+a.extra
        ceiling=n*(a.target*a.yield_rate-a.finish)
        sensor_limit=(ceiling-cost+r['sensor_in_components'])/n
        if a.sensor is not None:cost+=a.sensor*n-r['sensor_in_components']
        funded=cost+a.finish*n
        passes=(funded/a.target).to_integral_value(rounding=ROUND_CEILING)
        print(f'{label:24} {cost:9.2f} {cost/n:7.2f} {funded/(a.yield_rate*n):11.4f} {ceiling-cost:12.2f} {passes:6}/{n:<5} {sensor_limit:10.4f}')
if __name__=='__main__':run()
