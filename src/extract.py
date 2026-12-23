"""Read tern.ttl and tern.shapes.ttl from a folder and write onto.json beside this script.

Usage: python src/extract.py <folder>
"""
import sys,json
from pathlib import Path
from rdflib import *
from rdflib.namespace import SH,SKOS,OWL,RDFS,RDF
from rdflib.collection import Collection
T=sys.argv[1]
o=Graph().parse(T+'/tern.ttl',format='turtle'); s=Graph().parse(T+'/tern.shapes.ttl',format='turtle')
SDO=Namespace('https://schema.org/')
def q(u):
    if u is None: return None
    try: return s.namespace_manager.normalizeUri(u).strip('<>')
    except Exception: return str(u)
def targets(p):
    r=[]
    for x in s.objects(p,SH['class']): r.append(q(x))
    for x in s.objects(p,SH.datatype): r.append(q(x))
    for x in s.objects(p,SH.node): r.append('node:'+q(x))
    for k in (SH['or'],SH.xone):
        for l in s.objects(p,k):
            for i in Collection(s,l): r+=targets(i)
    return list(dict.fromkeys(r))
def path(p):
    x=s.value(p,SH.path)
    if isinstance(x,BNode):
        i=s.value(x,SH.inversePath)
        return '^'+q(i) if i else 'complex'
    return q(x)
out={}
for c in set(o.subjects(RDF.type,OWL.Class)):
    if isinstance(c,BNode): continue
    d=lambda p:str(o.value(c,p)) if o.value(c,p) else None
    out[q(c)]=dict(label=d(SKOS.prefLabel) or d(RDFS.label),df=d(SKOS.definition) or d(RDFS.comment),note=d(SKOS.scopeNote),ex=d(SKOS.example),
      sup=[q(x) for x in o.objects(c,RDFS.subClassOf) if not isinstance(x,BNode)],status=q(o.value(c,URIRef('http://purl.org/linked-data/registry#status'))),props=[])
for n in s.subjects(RDF.type,SH.NodeShape):
    for c in s.objects(n,SH.targetClass):
        e=out.setdefault(q(c),dict(label=str(s.value(n,RDFS.label)),df=str(s.value(n,SDO.description)),note=None,ex=None,sup=[],status=None,props=[]))
        for p in s.objects(n,SH.property):
            e['props'].append(dict(p=path(p),n=str(s.value(p,SDO.name) or s.value(p,SH.name) or ''),d=str(s.value(p,SDO.description) or s.value(p,SH.description) or ''),t=targets(p),min=s.value(p,SH.minCount) and int(s.value(p,SH.minCount)),max=s.value(p,SH.maxCount) and int(s.value(p,SH.maxCount)),k=q(s.value(p,SH.nodeKind)),st=q(s.value(p,URIRef('http://purl.org/linked-data/registry#status')))))
        e['props'].sort(key=lambda x:x['p'])
json.dump(out,open(Path(__file__).with_name('onto.json'),'w'),indent=1)
for k in sorted(out):
    e=out[k]; print('##',k,'<',e['sup'],e['status'],'|',(e['df'] or '')[:110])
    for p in e['props']: print('  ',p['p'],p['min'],p['max'],p['t'],p['k'] if not p['t'] else '')
