"""Side-by-side plan envelopes in mm. Assumes centered plugs and an
overlapping length of boot. Change pitch and widths for physical measurements.
Negative margin means the two envelopes conflict, not a penetration depth.
"""
from pathlib import Path
import csv

def margin(pitch, cable_width, case_extent):
    return pitch - cable_width/2 - case_extent

def sweep():
    extents = (22.4, 8.4, 7.5)
    for pitch in (14, 14.5, 15, 15.5, 16):
        for cable in (10,12.35,14,15,16,18):
            yield (pitch, cable, *(round(margin(pitch,cable,e),3) for e in extents))

if __name__ == '__main__':
    assert round(margin(15,12.35,7.5),3)==1.325
    assert margin(15,16,7.5)<0
    with Path(__file__).with_name('clearance.csv').open('w', newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['pitch_mm','neighbor_width_mm','A1_sensor_toward_mm','A1_sensor_away_mm','A2_either_side_mm'])
        w.writerows(sweep())
