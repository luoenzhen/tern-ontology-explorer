"""Check that index.html says what TERN's files say: nothing missing, and nothing that TERN doesn't say.
The summary is written by hand, so for that it only checks that TERN has every class it names.

Usage: python src/check.py <folder with tern.ttl and tern.shapes.ttl>

It reads TERN's files on its own, without extract.py or build.py, so that a mistake in those shows up here.
update.py runs it each time.
"""
import json,re,sys
from pathlib import Path
from rdflib import Graph,Literal,URIRef
from rdflib.collection import Collection
from rdflib.namespace import OWL,RDF,RDFS,SH,SKOS
SHAPE_TEXT=URIRef('https://schema.org/description'); STATUS=URIRef('http://purl.org/linked-data/registry#status')
KINDS={OWL.ObjectProperty:'object property',OWL.DatatypeProperty:'datatype property',OWL.AnnotationProperty:'annotation property',OWL.TransitiveProperty:'transitive property'}

class Words(str): raw=''
def words(text):
    """The letters and digits of a text, without its formatting or the addresses of its links. It remembers the text itself."""
    plain=re.sub(r'link:\S+?\[([^\]]*)\]',r'\1',str(text)); w=Words(re.sub(r'[\W_]+','',re.sub(r'\]\([^)]*\)',']',plain)).lower()); w.raw=' '.join(str(text).split())
    return w

def from_files(folder):
    onto,shapes=(Graph().parse(Path(folder)/f,format='turtle') for f in ('tern.ttl','tern.shapes.ttl'))
    def name(x): return shapes.namespace_manager.normalizeUri(x).strip('<>').replace('http://schema.org/','schema:') if isinstance(x,URIRef) else str(x)
    def named(x): return [x] if isinstance(x,URIRef) else [y for l in onto.objects(x,OWL.unionOf) for y in Collection(onto,l)]
    def types(x):
        found=[name(y) for p in (SH['class'],SH.datatype) for y in shapes.objects(x,p)]
        return found+[z for p in (SH['or'],SH.xone) for l in shapes.objects(x,p) for y in Collection(shapes,l) for z in types(y)]
    def way(p):   # the property that a shape is about, or None where it is a longer path
        path=shapes.value(p,SH.path); back=shapes.value(path,SH.inversePath)
        return f'inverse of {name(back)}' if back else name(path) if isinstance(path,URIRef) else None
    facts=set(); classes={c for c in onto.subjects(RDF.type,OWL.Class) if isinstance(c,URIRef)}
    def say(x,what,values): facts.update((name(x),what,v) for v in values if v!='')
    for c in classes:
        shape=[s for s in shapes.subjects(SH.targetClass,c) if not str(s).startswith('urn:')]
        status=onto.value(c,STATUS) or next((shapes.value(s,STATUS) for s in shape),None)
        say(c,'is a class',[True]); say(c,'is a kind of',map(name,onto.objects(c,RDFS.subClassOf)))
        say(c,'definition',map(words,onto.objects(c,SKOS.definition))); say(c,'editorial note',map(words,onto.objects(c,SKOS.editorialNote)))
        say(c,'notes',[''.join(sorted(words(t) for p in (SKOS.scopeNote,URIRef(str(RDFS)+'scopeNote')) for t in onto.objects(c,p)))])
        say(c,'example',map(words,onto.objects(c,SKOS.example))); say(c,'see also',map(str,onto.objects(c,RDFS.seeAlso)))
        say(c,'experimental',[True]*str(status).endswith('Experimental')); say(c,'deprecated',[True]*(onto.value(c,OWL.deprecated,default=Literal(False)).toPython() is True))
        say(c,'number of extra rules',[n for n in [sum(len(list(shapes.objects(s,SH['or'])))+sum(way(p) is None for p in shapes.objects(s,SH.property)) for s in shapes.subjects(SH.targetClass,c))] if n])
    used=set()
    for s,c in shapes.subject_objects(SH.targetClass):
        for p in shapes.objects(s,SH.property):
            used.add(shapes.value(p,SH.path))
            if c not in classes or not way(p): continue
            at=f'{name(c)}, {way(p)}'
            facts.add((at,'at least',int(shapes.value(p,SH.minCount,default=0)))); facts.add((at,'at most',int(shapes.value(p,SH.maxCount,default=0))))
            facts.update((at,what,v) for what,v in [('shape says',words(shapes.value(p,SHAPE_TEXT,default=''))),('shape note',words(shapes.value(p,SKOS.scopeNote,default=''))),('experimental',str(shapes.value(p,STATUS)).endswith('Experimental'))] if v)
            facts.update((at,'allows',name(v)) for v in [*(y for l in shapes.objects(p,SH['in']) for y in Collection(shapes,l)),*shapes.objects(p,SH.hasValue)])
            facts.update((at,'value',t) for t in types(p))
    for x in {x for t in [RDF.Property,*KINDS] for x in onto.subjects(RDF.type,t)}:
        say(x,'definition',map(words,list(onto.objects(x,SKOS.definition)) or onto.objects(x,RDFS.comment)))
        say(x,'notes',[words(t) for p in (SKOS.scopeNote,SKOS.note) for t in onto.objects(x,p)]); say(x,'example',map(words,onto.objects(x,SKOS.example)))
        say(x,'see also',map(str,onto.objects(x,RDFS.seeAlso))); say(x,'defined by',map(str,onto.objects(x,RDFS.isDefinedBy)))
        say(x,'is a kind of',map(name,onto.objects(x,RDFS.subPropertyOf))); say(x,'inverse of',map(name,[*onto.objects(x,OWL.inverseOf),*onto.subjects(OWL.inverseOf,x)]))
        say(x,'links to',[name(y) for r in onto.objects(x,RDFS.range) for y in named(r)]); say(x,'belongs to',[name(y) for d in onto.objects(x,RDFS.domain) for y in named(d)])
        say(x,'kind',[k for t,k in KINDS.items() if (x,RDF.type,t) in onto]); say(x,'deprecated',[True]*(onto.value(x,OWL.deprecated,default=Literal(False)).toPython() is True))
        say(x,'belongs to no class',[True]*(x not in used))
    return facts

def data(html,n): return json.JSONDecoder().raw_decode(html[re.search(rf'const {n}=(?=[\[{{"])',html).end():])[0]
def from_page(html,known):
    classes,about,loose=(data(html,n) for n in 'DAH'); facts=set()
    def say(x,what,values): facts.update((x,what,v) for v in values if v!='')
    for k,c in classes.items():
        say(k,'is a class',[True]); say(k,'is a kind of',c['s']); say(k,'definition',[words(c['d'])]); say(k,'editorial note',[words(c['ed'])])
        say(k,'example',map(words,c['e'])); say(k,'see also',c['see']); say(k,'experimental',[True]*bool(c['x'])); say(k,'deprecated',[True]*bool(c['old'])); say(k,'number of extra rules',[len(c['r'])]*bool(c['r']))
        # the page puts several notes in one text, so take them in whatever order TERN's file gives them
        note=words(c['n']); say(k,'notes',[next((v for x,w,v in known if (x,w)==(k,'notes') and sorted(v)==sorted(note)),note)])
        for path,low,high,kinds,text,trial,_,allowed,extra,asks,_ in c['p']:
            at=f'{k}, {path}'; facts.update([(at,'at least',low),(at,'at most',high)])
            facts.update((at,what,v) for what,v in [('shape says',words(text)),('shape note',words(extra)),('experimental',bool(trial))] if v); facts.update((at,'allows',v) for v in allowed)
            # Where the value comes from tern.ttl or from words, or is only a kind of node, the shape names no type to compare with
            facts.update((at,'value',t) for t in asks or kinds if any((x,w)==(at,'value') for x,w,_ in known) and t not in ('IRI','Literal','IRI or literal','IRI or blank node','any value'))
    for k,p in about.items():
        for key,what,tidy in [('d','definition',words),('n','notes',words),('e','example',words),('see','see also',str),('by','defined by',str),('up','is a kind of',str),('inv','inverse of',str),('r','links to',str),('dm','belongs to',str),('k','kind',str)]: say(k,what,map(tidy,p[key]))
        say(k,'deprecated',[True]*bool(p['old'])); say(k,'belongs to no class',[True]*(k in loose))
    return facts

def main():
    html=(Path(__file__).parent.parent/'index.html').read_text(encoding='utf-8'); wanted=from_files(sys.argv[1]); shown=from_page(html,wanted)
    classes={x.split(':')[1] for x,what,_ in wanted if what=='is a class'}; unknown=[n for n in re.findall('`([^`]+)`',data(html,'M')) if n not in classes]
    show=lambda facts:''.join(f"\n- {x}: {what}{'' if v is True else ': '+str(getattr(v,'raw',v))[:140]}" for x,what,v in sorted(facts,key=str)[:20])+(f'\n- and {len(facts)-20} more' if len(facts)>20 else '')
    missing,extra=wanted-shown,shown-wanted
    if missing: print(f"In TERN's files but not on the page ({len(missing)}):{show(missing)}\n")
    if extra: print(f"On the page but not in TERN's files ({len(extra)}):{show(extra)}\n")
    if unknown: print(f"The summary, src/summary.md, names classes that TERN doesn't have: {', '.join(unknown)}\n")
    if missing or extra or unknown: return 1
    print(f"All {len(wanted):,} facts in TERN's files are on the page, and nothing else.")
if __name__=='__main__': sys.exit(main())
