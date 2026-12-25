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
    t=re.sub(r'link:(\S+?)\[([^\]]*)\]',r'[\2](\1)',t)   # one way of writing links; the page turns them into real ones
    t=re.sub(r'(?<![\w*])\*(\w+)\*(?![\w*])',r'\1',t).replace('_MUST_','must').replace('_MAY_','may')
    return re.sub(r'\s*\n\s*','\n',t).strip()
fix=lambda x:x.replace('http://schema.org/','schema:')
# tern.ttl leads: the map has every class it defines. The shapes only say which class uses which property, and how many.
keys=sorted(d,key=lambda k:k.split(':')[1].lower())
same=lambda x:re.sub(r'[\W_]+','',re.sub(r'\]\([^)]*\)','',clean(x))).lower()
props=src['properties']
out={}
for k in keys:
    e=d[k]; ps=[]; rules=[[clean(r['d']),r['any'],[clean(x) for x in r['options']]] for r in e['rules']]
    for p in e['props']:
        if p['p']=='complex': rules.append([clean(p['d']),[],[]]); continue
        mn=int(p['min'] or 0); mx=int(p['max']) if p['max'] else 0
        kinds={'sh:IRI':'IRI','sh:Literal':'Literal','sh:IRIOrLiteral':'IRI or literal','sh:BlankNodeOrIRI':'IRI or blank node'}
        t=[kinds.get(x) or fix(x) for x in p['t']]; says=[fix(x) for x in props.get(p['p'],{}).get('range',[])]   # what tern.ttl says it links to
        if not t and 'given as the IRI of a `tern:Method`' in p['d']: t=['tern:Method']   # TERN's description says so, the shape only asks for an IRI
        if not t: t=[kinds.get(p['k'],'any value')]
        shape=[]
        if says:
            if set(t)!=set(says) and t not in (['IRI'],['IRI or blank node'],['any value']): shape=t   # the shape asks for something else
            t=says
        iri=(p['k'] in ('sh:IRI','sh:BlankNodeOrIRI') and t not in (['IRI'],['IRI or blank node'])) and (1 if p['k']=='sh:IRI' else 2) or 0; new=int((p['st'] or '').endswith('Experimental'))
        ps.append([fix(p['p']),mn,mx,t,clean(p['d']),new,iri,p['allowed'],clean(p['note']),shape,
            clean(p['message']) if t==['any value'] and re.search(r'\bIRI\b|literal',p['message']) else ''])   # a limit that TERN states only in words
    out[k]=dict(d=clean(e['df']),g=clean(e['shapeText']) if e['df'] and same(e['shapeText'])!=same(e['df']) else '',
        l=e['label'] if same(e['label'])!=same(k.split(':')[1]) else '',old=e['deprecated'],ed=clean(e['editorial']),shape=e['shape'],n=clean(e['note']),e=[clean(x).replace('**','').replace('\n',' ') for x in e['ex']],s=[x for x in e['sup']],x=(e['status'] or '').endswith('Experimental'),p=ps,r=rules,see=e['see'],
        up=[x for x in e['sup'] if x in d])
# TERN's general definition, notes, example and references for a property
flat=lambda x:clean(x).replace('**','').replace('\n',' ')
about={fix(k):dict(d=[flat(x) for x in v['definition']],n=[flat(x) for x in v['notes']],e=[flat(x) for x in v['example']],see=v['see'],r=[fix(x) for x in v['range']],up=v['parents'],inv=v['inverse'],old=v['deprecated']) for k,v in props.items()}
js=lambda x:json.dumps(x,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
html=open(Path(__file__).with_name('page.src.html')).read().replace('/*DATA*/null',js(out)).replace('/*ABOUT*/null',js(about))
day=date.fromisoformat(source['date'])
html=html.replace('<!--VERSION-->',src['version']).replace('<!--DATE-->',f'{day.day} {day:%B %Y}').replace('<!--COMMIT-->',source['commit']).replace('/*NAMES*/null',js(source['diagrams']))
html=html.replace('<!--N-->',str(len(keys))).replace('<!--LOOSE-->',', '.join(f'<code>{x}</code>' for x in src['looseShapes'])).replace('/*UNUSED*/null',js(src['unusedProperties']))
bare=[k for k in keys if not d[k]['shape']]
html=html.replace('<!--BARE-->',', '.join(f'<code>{k.removeprefix("tern:")}</code>' for k in bare)).replace('<!--BARECOUNT-->',str(len(bare)))
(Path(__file__).parent.parent/'index.html').write_text(html); print(len(out),sum(len(v['p']) for v in out.values()),len(html))
