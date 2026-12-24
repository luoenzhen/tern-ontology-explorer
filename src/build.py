"""Fill page.src.html with the data in onto.json and write index.html.

Usage: python src/build.py
"""
from pathlib import Path
import json,re
src=json.load(open(Path(__file__).with_name('onto.json'))); d=src['classes']
from datetime import date
source=json.load(open(Path(__file__).with_name('source.json')))   # which of TERN's commits the data is from, and TERN's diagram names
def clean(t):
    if not t: return ''
    t=re.sub(r'link:(\S+?)\[([^\]]*)\]',r'\2',t); t=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',t)
    t=re.sub(r'\*([A-Z]\w+)\*',r'\1',t).replace('_MUST_','must').replace('_MAY_','may')
    return re.sub(r'\s*\n\s*','\n',t).strip()
fix=lambda x:x.replace('http://schema.org/','schema:')
# The map has every class that a SHACL shape applies to.
keys=sorted((k for k in d if d[k]['shape']),key=lambda k:k.split(':')[1].lower())
def nearest(k):   # parents on the map, looking past classes that have no shape
    return list(dict.fromkeys(x for s in d[k]['sup'] for x in ([s] if s in keys else nearest(s) if s in d else [])))
def below(k): return sorted({c for c in keys if k in d[c]['sup']})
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
        iri=(p['k'] in ('sh:IRI','sh:BlankNodeOrIRI') and t not in (['IRI'],['IRI or blank node'])) and (1 if p['k']=='sh:IRI' else 2) or 0; new=int((p['st'] or '').endswith('Experimental'))
        ps.append([fix(p['p']),mn,mx,t,clean(p['d']),new,iri,p['allowed'],clean(p['note']),
            clean(p['message']) if t==['any value'] and re.search(r'\bIRI\b|literal',p['message']) else ''])   # a limit that TERN states only in words
    same=lambda x:re.sub(r'[\W_]+','',clean(x)).lower()
    out[k]=dict(d=clean(e['df']),g=clean(e['general']) if same(e['general'])!=same(e['df']) else '',n=clean(e['note']),e=[clean(x).replace('**','').replace('\n',' ') for x in e['ex']],s=[x for x in e['sup']],x=(e['status'] or '').endswith('Experimental'),p=ps,r=rules,see=e['see'],
        up=nearest(k),via=[[s,nearest(s)] for s in e['sup'] if s in d and s not in keys],   # parents and subclasses that have no shape
        kids=[[c,below(c)] for c in sorted(d) if c not in keys and k in d[c]['sup']])
# TERN's general definition, notes, example and references for a property
flat=lambda x:clean(x).replace('**','').replace('\n',' ')
about={fix(k):[[flat(x) for x in v['definition']],[flat(x) for x in v['notes']],[flat(x) for x in v['example']],v['see']] for k,v in src['properties'].items()}
about={k:v for k,v in about.items() if any(p[0]==k for e in out.values() for p in e['p'])}
js=lambda x:json.dumps(x,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
others=sorted(set(d)-set(keys),key=lambda k:k.split(':')[1])
html=open(Path(__file__).with_name('page.src.html')).read().replace('/*DATA*/null',js(out)).replace('/*ABOUT*/null',js(about))
shown={p[0] for v in out.values() for p in v['p']}
hidden=others+sorted(({fix(p['p']) for k in others for p in d[k]['props'] if p['p']!='complex'}|set(src['unusedProperties']))-shown)
html=html.replace('/*HIDDEN*/null',js(hidden)).replace('<!--OTHERS-->',', '.join(f'<code>{k.removeprefix("tern:")}</code>' for k in others)).replace('<!--OTHERCOUNT-->',str(len(others)))
unused=src['unusedProperties']
day=date.fromisoformat(source['date'])
html=html.replace('<!--VERSION-->',src['version']).replace('<!--DATE-->',f'{day.day} {day:%B %Y}').replace('<!--COMMIT-->',source['commit']).replace('/*NAMES*/null',js(source['diagrams']))
html=html.replace('<!--N-->',str(len(keys))).replace('<!--LOOSE-->',', '.join(f'<code>{x}</code>' for x in src['looseShapes']))
html=html.replace('<!--UNUSED-->',', '.join(f'<code>{x.removeprefix("tern:")}</code>' for x in unused)).replace('<!--UNUSEDCOUNT-->',str(len(unused)))
(Path(__file__).parent.parent/'index.html').write_text(html); print(len(out),sum(len(v['p']) for v in out.values()),len(html))
