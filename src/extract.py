"""Read tern.ttl and tern.shapes.ttl from a folder and write onto.json beside this script.

From TERN's other shapes files, if they are there too, it only notes which classes they have rules for.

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
            for i in Collection(s,l): r+=targets(i) or [k for k in [kind(i)] if k]   # an option can be just "any literal"
    return list(dict.fromkeys(r))
def path(p):
    x=s.value(p,SH.path)
    if isinstance(x,BNode):
        i=s.value(x,SH.inversePath)
        return 'inverse of '+q(i) if i else 'complex'
    return q(x)
def kind(p):
    x=s.value(p,SH.nodeKind)
    if isinstance(x,BNode):   # two shapes list the kinds in a nested sh:in
        k={q(y) for l in s.objects(x,SH['in']) for y in Collection(s,l)}
        return 'sh:BlankNodeOrIRI' if k=={'sh:IRI','sh:BlankNode'} else None
    return q(x)
def allowed(p):
    r=[q(x) for l in s.objects(p,SH['in']) for x in Collection(s,l)]+[q(x) for x in s.objects(p,SH.hasValue)]
    return [str(x) for x in r]
STATUS=URIRef('http://purl.org/linked-data/registry#status')
def text(n): return str(s.value(n,SDO.description) or s.value(n,SH.description) or s.value(n,SDO.name) or '')
def option(n):
    # Name the property when TERN's own text leaves it out. An option can have options of its own, in another shape.
    p=s.value(n,SH.path); d=text(n)
    return dict(d=f'`{q(p)}`: {d}' if isinstance(p,URIRef) and q(p) not in d else d,st=q(s.value(n,STATUS) or next((s.value(x,STATUS) for x in s.objects(n,SH.property)),None)),
        options=[option(i) for x in s.objects(n,SH.node) for l in s.objects(x,SH['or']) for i in Collection(s,l)])
RDFS_NOTE=URIRef(str(RDFS)+'scopeNote')   # TERN uses this once, on Method
def gone(x): return str(o.value(x,OWL.deprecated)).lower()=='true'
def named(x):   # the classes or datatypes that a range names, also inside a union
    return [q(x)] if isinstance(x,URIRef) else [q(y) for l in o.objects(x,OWL.unionOf) for y in Collection(o,l)]
def rules(n):
    # A rule on the whole class: at least one of these options has to hold.
    r=[]
    for l in s.objects(n,SH['or']):
        paths=[]; options=list(Collection(s,l))
        for i in options:
            ps=[p for p in s.objects(i,SH.property)]
            if len(ps)==1 and s.value(ps[0],SH.minCount) and isinstance(s.value(ps[0],SH.path),URIRef) and not s.value(ps[0],SH.qualifiedValueShape): paths.append(path(ps[0]))
        if len(paths)==len(options): r.append(dict(d=str(s.value(n,SH.message)),any=paths,options=[]))
        else: r.append(dict(d=text(n),any=[],options=[option(i) for i in options]))
    return r
def prop(p): return dict(p=path(p),n=str(s.value(p,SDO.name) or s.value(p,SH.name) or ''),d=str(s.value(p,SDO.description) or s.value(p,SH.description) or ''),t=targets(p),min=s.value(p,SH.minCount) and int(s.value(p,SH.minCount)),max=s.value(p,SH.maxCount) and int(s.value(p,SH.maxCount)),k=kind(p),message=str(s.value(p,SH.message) or ''),note=str(s.value(p,SKOS.scopeNote) or ''),allowed=allowed(p),st=q(s.value(p,STATUS)))
out={}
for c in sorted(set(o.subjects(RDF.type,OWL.Class))):
    if isinstance(c,BNode): continue
    d=lambda p:str(o.value(c,p)) if o.value(c,p) else None
    out[q(c)]=dict(label=d(SKOS.prefLabel) or d(RDFS.label),df=d(SKOS.definition) or d(RDFS.comment),note='\n'.join(str(x) for p in (SKOS.scopeNote,RDFS_NOTE) for x in sorted(o.objects(c,p))) or None,see=sorted(str(x) for x in o.objects(c,RDFS.seeAlso)),ex=sorted(str(x) for x in o.objects(c,SKOS.example)),
      sup=sorted(q(x) for x in o.objects(c,RDFS.subClassOf) if not isinstance(x,BNode)),status=q(o.value(c,URIRef('http://purl.org/linked-data/registry#status'))),props=[],rules=[],shape=False,shapeText='',shapeStatus=None,deprecated=gone(c),editorial=str(o.value(c,SKOS.editorialNote) or ''))
strays=[]
for n in sorted(s.subjects(RDF.type,SH.NodeShape)):
    for c in s.objects(n,SH.targetClass):
        # tern.ttl says which classes there are. The daily check reports a shape for any other class.
        if q(c) not in out: strays.append(q(c)); continue
        e=out[q(c)]
        e['rules']+=rules(n); e['shape']=True
        # tern.ttl leads. The shape fills in a status that it leaves out, and its description is kept to show where it differs.
        if not str(n).startswith('urn:'):
            e['shapeText']=str(s.value(n,SDO.description) or '')
            st=s.value(n,STATUS); e['shapeStatus']=q(st)
            if st and not e['status']: e['status']=q(st)
        for p in s.objects(n,SH.property):
            e['props'].append(prop(p))
        e['props'].sort(key=lambda x:x['p'])
# What tern.ttl itself says about each property. The shapes describe the same property class by class.
about={}
KINDS={OWL.ObjectProperty:'object property',OWL.DatatypeProperty:'datatype property',OWL.AnnotationProperty:'annotation property',OWL.TransitiveProperty:'transitive property'}
defined={x for t in (OWL.ObjectProperty,OWL.DatatypeProperty,OWL.AnnotationProperty,OWL.TransitiveProperty,RDF.Property) for x in o.subjects(RDF.type,t)}
for x in sorted({y for y in s.objects(None,SH.path) if isinstance(y,URIRef)}|defined):
    say=lambda *ps:[str(v) for p in ps for v in sorted(o.objects(x,p))]
    e=dict(label=str(o.value(x,RDFS.label) or ''),kind=sorted(v for t,v in KINDS.items() if (x,RDF.type,t) in o),definedBy=say(RDFS.isDefinedBy),definition=say(SKOS.definition) or say(RDFS.comment),notes=say(SKOS.scopeNote,SKOS.note),example=say(SKOS.example),see=say(RDFS.seeAlso),
        range=[y for r in sorted(o.objects(x,RDFS.range),key=str) for y in named(r)],domain=[y for r in o.objects(x,RDFS.domain) for y in named(r)],
        parents=sorted(q(y) for y in o.objects(x,RDFS.subPropertyOf)),inverse=sorted({q(y) for y in o.objects(x,OWL.inverseOf)}|{q(y) for y in o.subjects(OWL.inverseOf,x)}),deprecated=gone(x))
    if x in defined or any(e.values()): about[q(x)]=e
# Properties that tern.ttl defines and no class uses. Some have a shape, but one that isn't attached to a class.
used={s.value(p,SH.path) for n in s.subjects(SH.targetClass,None) for p in s.objects(n,SH.property)}
unused=sorted(q(x) for x in defined if x not in used)
# Shapes that don't say which class they apply to
SHAPES='https://w3id.org/tern/shapes/'
loose={str(n).split('/')[-1]:sorted((prop(p) for p in s.objects(n,SH.property)),key=lambda x:x['p']) for n in sorted(s.subjects(RDF.type,SH.NodeShape)) if not s.value(n,SH.targetClass) and str(n).startswith(SHAPES)}
# Shapes for a single property that no class's shape includes
free=sorted((prop(p) for p in s.subjects(SH.path) if str(p).startswith(SHAPES) and not list(s.subject_predicates(p))),key=lambda x:x['p'])
# Classes of tern.ttl that TERN's other shapes files have rules for
other={f:sorted({q(c) for c in Graph().parse(f'{T}/{f}',format='turtle').objects(None,SH.targetClass)}&set(out)) for f in ('dcat-shapes.ttl','tern.ecoplots.shapes.ttl') if Path(T,f).exists()}
# What TERN says about the ontology itself
ont=next(o.subjects(RDF.type,OWL.Ontology)); who=lambda x:str(o.value(x,SDO.name) or x); names=lambda p:sorted(who(x)+''.join(f' ({who(y)})' for y in o.objects(x,SDO.affiliation)) for x in o.objects(ont,p))
intro=dict(definition=str(o.value(ont,SKOS.definition) or ''),provenance=str(o.value(ont,DCTERMS.provenance) or ''),creators=names(SDO.creator),contributors=names(SDO.contributor),publisher=names(SDO.publisher),created=str(o.value(ont,SDO.dateCreated) or ''),modified=str(o.value(ont,SDO.dateModified) or ''),imports=sorted(str(x) for x in o.objects(ont,OWL.imports)))
version=str(next(o.objects(None,OWL.versionInfo)))
# Every kind of statement in the two files, so that the daily check can point out one that the page has never had to show
kindsOf={f:sorted({q(p) for p in g.predicates()}) for f,g in (('tern.ttl',o),('tern.shapes.ttl',s))}
json.dump(dict(version=version,ontology=intro,classes=out,looseShapes=loose,looseProperties=free,otherShapes=other,strayShapes=sorted(set(strays)),statements=kindsOf,prefixes={k:str(v) for k,v in sorted(s.namespaces())},properties=about,unusedProperties=unused),open(Path(__file__).with_name('onto.json'),'w'),indent=1)
for k in sorted(out):
    e=out[k]; print('##',k,'<',e['sup'],e['status'],'|',(e['df'] or '')[:110])
    for p in e['props']: print('  ',p['p'],p['min'],p['max'],p['t'],p['k'] if not p['t'] else '')
