"""Read-only pilot audit. Compare the stored CAM to a fresh KiCad build."""
from pathlib import Path
from zipfile import ZipFile
import csv, json, re, subprocess, tempfile, hashlib
root=Path(__file__).resolve().parents[1]
m=root/'manufacturing'
def normal(name,raw):
    if name.endswith('gbrjob'):
        o=json.loads(raw);o['Header'].pop('CreationDate',None)
        return o
    # Leave dimensional, drill tool and all other headers intact.
    return re.sub(rb'(?m)^(?:%TF\.CreationDate,|G04 Created by |; #@! TF\.CreationDate,|; DRILL file .+ date |; Created by KiCad).*$',b'',raw)
def main():
    sites=list(csv.DictReader((m/'Pilot-sites.csv').open()))
    assert len(sites)==10 and sum(int(s['Populate']) for s in sites)==137
    assert {s['Suggested site']:int(s['Populate']) for s in sites}=={
        **{'L'+str(i):23 for i in range(1,6)},**{'R'+str(i):0 for i in range(1,5)},'R5':22}
    with tempfile.TemporaryDirectory() as d:
        fresh=Path(d)/'new.zip'
        subprocess.run(['sh','test/check_board.sh',str(fresh)],cwd=root,check=True)
        with ZipFile(m/'A6-review-only.zip') as old,ZipFile(fresh) as new:
            assert old.testzip() is None and len(old.namelist())==12 and sorted(old.namelist())==sorted(new.namelist())
            for name in old.namelist():
                assert normal(name,old.read(name))==normal(name,new.read(name)),name
    print('All 12 archived CAM files agree with a fresh export after removing generation timestamps.')
if __name__=='__main__':main()
