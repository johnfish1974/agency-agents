import argparse,json,pathlib
parser=argparse.ArgumentParser()
parser.add_argument('--out',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parent/'run-output')
p=parser.parse_args().out
x=json.loads((p/'observations.json').read_text())
out=[]
for c in x['cases']:
    rows=[];prev=0
    for s in c['snapshots']:
        b=s['browser'];ev=s['server_http_requests'][prev:];prev+=len(ev)
        rows.append({"step":s['step'],"receipt":b['receipt'],"cookie":b['cookie'],"checkboxes":[b['analyticsChecked'],b['marketingChecked']],"policy_version":b['version'],"queue":b['queued'],"new_requests":[{k:v for k,v in e.items() if k not in ('sid','http_cookie_header')} for e in ev]})
    out.append({"site":c['site'],"case":c['case'],"initial_buttons":c['snapshots'][0]['browser']['buttons'],"snapshots":rows})
(p/'evidence-compact.json').write_text(json.dumps({"browser":x['browser'],"scope":x['scope'],"cases":out},indent=2),encoding='utf8')
for c in out:
    r=c['snapshots'][-1]; print(c['site'],c['case'],[e['kind']+':'+e['purpose']+':'+e['recipient'] for s in c['snapshots'] for e in s['new_requests']],None if r['receipt'] is None else r['receipt']['purposes'],r['cookie'])
