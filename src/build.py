"""Fill page.src.html with the data in onto.json and diagrams.json and write index.html.

Usage: python src/build.py
"""
from pathlib import Path
import json,re
d=json.load(open(Path(__file__).with_name('onto.json')))
diagrams=json.load(open(Path(__file__).with_name('diagrams.json')))
def clean(t):
    if not t: return ''
    t=re.sub(r'link:(\S+?)\[([^\]]*)\]',r'\2',t); t=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',t)
    t=re.sub(r'\*([A-Z]\w+)\*',r'\1',t).replace('_MUST_','must').replace('_MAY_','may')
    return re.sub(r'\s*\n\s*','\n',t).strip()
fix=lambda x:x.replace('http://schema.org/','schema:')
names='Survey SiteVisit Sampling Observation ObservationCollection Intervention FeatureOfInterest Sample Site Transect MaterialSample IGSN Result Value Taxon Float Integer Text Boolean Date DateTime IRI Attribute Platform Deployment System Sampler Sensor Calibration Procedure Method Input RDFDataset'.split()
keys=['tern:'+n for n in names]+['prov:Association','prov:Attribution','time:Instant','time:Interval','time:Duration']
out={}
for k in keys:
    e=d[k]; ps=[]; rules=[[clean(r['d']),r['any'],[clean(x) for x in r['options']]] for r in e['rules']]
    for p in e['props']:
        if p['p']=='complex': rules.append([clean(p['d']),[],[]]); continue
        mn=int(p['min'] or 0); mx=int(p['max']) if p['max'] else 0
        t=[fix(x) for x in p['t']]
        if not t and 'given as the IRI of a `tern:Method`' in p['d']: t=['tern:Method']   # TERN's description says so, the shape only asks for an IRI
        if not t: t=[{'sh:IRI':'IRI','sh:Literal':'Literal','sh:IRIOrLiteral':'IRI or literal','sh:BlankNodeOrIRI':'IRI or blank node'}.get(p['k'],'any value')]
        iri=int(p['k']=='sh:IRI' and t!=['IRI']); new=int((p['st'] or '').endswith('Experimental'))
        ps.append([fix(p['p']),mn,mx,t,clean(p['d']),new,iri,p['allowed']])
    out[k]=dict(d=clean(e['df']),n=clean(e['note']),e=clean(e['ex']).replace('**','').replace('\n',' '),s=[x for x in e['sup']],x=(e['status'] or '').endswith('Experimental'),p=ps,r=rules)
js=lambda x:json.dumps(x,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
others=sorted(set(d)-set(keys),key=lambda k:k.split(':')[1])
html=open(Path(__file__).with_name('page.src.html')).read().replace('/*DATA*/null',js(out)).replace('/*DIAGRAMS*/null',js(diagrams))
html=html.replace('<!--OTHERS-->',', '.join(f'<code>{k.removeprefix("tern:")}</code>' for k in others)).replace('<!--OTHERCOUNT-->',str(len(others)))
(Path(__file__).parent.parent/'index.html').write_text(html); print(len(out),sum(len(v['p']) for v in out.values()),len(html))
