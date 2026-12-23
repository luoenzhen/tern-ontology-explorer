"""Fill page.src.html with the data in onto.json and write index.html.

Usage: python src/build.py
"""
from pathlib import Path
import json,re
d=json.load(open(Path(__file__).with_name('onto.json')))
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
    e=d[k]; ps=[]; rules=[]
    for p in e['props']:
        if p['p']=='complex': rules.append(clean(p['d'])); continue
        mn=int(p['min'] or 0); mx=int(p['max']) if p['max'] else 0
        t=[fix(x) for x in p['t']]
        if p['p']=='tern:hasMethod' and not t: t=['tern:Method']   # as drawn in the Procedure diagram
        if k=='tern:Procedure' and p['p']=='tern:vocabulary' and not t: t=['skos:ConceptScheme','skos:Collection','owl:Ontology']   # as drawn
        if not t: t=[{'sh:IRI':'IRI','sh:Literal':'Literal','sh:IRIOrLiteral':'IRI or literal','sh:BlankNodeOrIRI':'IRI or blank node'}.get(p['k'],'any value')]
        desc=clean(p['d']); desc='' if desc.startswith('This SHACL shape') else desc
        ps.append([fix(p['p']),mn,mx,t,desc])
    out[k]=dict(d=clean(e['df']),n=clean(e['note']),s=[x for x in e['sup']],x=(e['status'] or '').endswith('Experimental'),p=ps,r=rules)
    if rules: print(k,rules)
html=open(Path(__file__).with_name('page.src.html')).read().replace('/*DATA*/null',json.dumps(out,separators=(',',':'),ensure_ascii=False).replace('</','<\\/'))
(Path(__file__).parent.parent/'index.html').write_text(html); print(len(out),sum(len(v['p']) for v in out.values()),len(html))
