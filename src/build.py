"""Fill page.src.html with the data in onto.json and diagrams.json and write index.html.

Usage: python src/build.py
"""
from pathlib import Path
import json,re
src=json.load(open(Path(__file__).with_name('onto.json'))); d=src['classes']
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
        kinds={'sh:IRI':'IRI','sh:Literal':'Literal','sh:IRIOrLiteral':'IRI or literal','sh:BlankNodeOrIRI':'IRI or blank node'}
        t=[kinds.get(x) or fix(x) for x in p['t']]
        if not t and 'given as the IRI of a `tern:Method`' in p['d']: t=['tern:Method']   # TERN's description says so, the shape only asks for an IRI
        if not t: t=[kinds.get(p['k'],'any value')]
        iri=int(p['k']=='sh:IRI' and t!=['IRI']); new=int((p['st'] or '').endswith('Experimental'))
        ps.append([fix(p['p']),mn,mx,t,clean(p['d']),new,iri,p['allowed'],clean(p['note'])])
    out[k]=dict(d=clean(e['df']),n=clean(e['note']),e=clean(e['ex']).replace('**','').replace('\n',' '),s=[x for x in e['sup']],x=(e['status'] or '').endswith('Experimental'),p=ps,r=rules,see=e['see'],
        kids=sorted(c for c in d if c not in keys and k in d[c]['sup']),   # subclasses and links from classes that are not on the map
        refs=[[c,[fix(p['p']) for p in d[c]['props'] if k in p['t']]] for c in sorted(d) if c not in keys and any(k in p['t'] for p in d[c]['props'])])
# TERN's general definition, notes, example and references for a property
flat=lambda x:clean(x).replace('**','').replace('\n',' ')
about={fix(k):[[flat(x) for x in v['definition']],[flat(x) for x in v['notes']],[flat(x) for x in v['example']],v['see']] for k,v in src['properties'].items()}
about={k:v for k,v in about.items() if any(p[0]==k for e in out.values() for p in e['p'])}
js=lambda x:json.dumps(x,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
others=sorted(set(d)-set(keys),key=lambda k:k.split(':')[1])
html=open(Path(__file__).with_name('page.src.html')).read().replace('/*DATA*/null',js(out)).replace('/*DIAGRAMS*/null',js(diagrams)).replace('/*ABOUT*/null',js(about))
shown={p[0] for v in out.values() for p in v['p']}
hidden=others+sorted(({fix(p['p']) for k in others for p in d[k]['props'] if p['p']!='complex'}|set(src['unusedProperties']))-shown)
html=html.replace('/*HIDDEN*/null',js(hidden)).replace('<!--OTHERS-->',', '.join(f'<code>{k.removeprefix("tern:")}</code>' for k in others)).replace('<!--OTHERCOUNT-->',str(len(others)))
unused=src['unusedProperties']
html=html.replace('<!--UNUSED-->',', '.join(f'<code>{x.removeprefix("tern:")}</code>' for x in unused)).replace('<!--UNUSEDCOUNT-->',str(len(unused)))
(Path(__file__).parent.parent/'index.html').write_text(html); print(len(out),sum(len(v['p']) for v in out.values()),len(html))
