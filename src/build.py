"""Fill page.src.html with the data in onto.json and write index.html.

Usage: python src/build.py
"""
from datetime import date
from pathlib import Path
import json,re
src=json.load(open(Path(__file__).with_name('onto.json'))); d=src['classes']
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
trial=lambda st:int((st or '').endswith('Experimental'))
def option(x): return [clean(x['d']),trial(x['st']),list(map(option,x['options']))]
def row(p):
    mn=int(p['min'] or 0); mx=int(p['max']) if p['max'] else 0
    kinds={'sh:IRI':'IRI','sh:Literal':'Literal','sh:IRIOrLiteral':'IRI or literal','sh:BlankNodeOrIRI':'IRI or blank node'}
    t=[kinds.get(x) or fix(x) for x in p['t']]; says=[fix(x) for x in props.get(p['p'],{}).get('range',[])]   # what tern.ttl says it links to
    if not t and 'given as the IRI of a `tern:Method`' in p['d']: t=['tern:Method']   # TERN's description says so, the shape only asks for an IRI
    if not t: t=[kinds.get(p['k'],'any value')]
    shape=[]
    if says:
        if set(t)!=set(says) and t not in (['IRI'],['IRI or blank node'],['any value']): shape=t   # the shape asks for something else
        t=says
    iri=(p['k'] in ('sh:IRI','sh:BlankNodeOrIRI') and t not in (['IRI'],['IRI or blank node'])) and (1 if p['k']=='sh:IRI' else 2) or 0; new=trial(p['st'])
    return [fix(p['p']),mn,mx,t,clean(p['d']),new,iri,p['allowed'],clean(p['note']),shape,
        clean(p['message']) if t==['any value'] and re.search(r'\bIRI\b|literal',p['message']) else '']   # a limit that TERN states only in words
out={}
for k in keys:
    e=d[k]; ps=[]; rules=[[clean(r['d']),r['any'],list(map(option,r['options'])),0] for r in e['rules']]
    for p in e['props']:
        if p['p']=='complex': rules.append([clean(p['d']),[],[],trial(p['st'])])
        else: ps.append(row(p))
    out[k]=dict(d=clean(e['df']),g=clean(e['shapeText']) if e['df'] and same(e['shapeText'])!=same(e['df']) else '',
        l=e['label'] if same(e['label'])!=same(k.split(':')[1]) else '',old=e['deprecated'],ed=clean(e['editorial']),shape=e['shape'],n=clean(e['note']),e=[clean(x).replace('**','').replace('\n',' ') for x in e['ex']],s=[x for x in e['sup']],x=trial(e['status']),sx=re.split('status',e['shapeStatus'])[-1].lower() if e['shapeStatus'] and e['shapeStatus']!=e['status'] else '',p=ps,r=rules,see=e['see'],
        up=[x for x in e['sup'] if x in d])
# A property can ask for a class from another ontology that has a kind of its own on the map, such as ssn-system:SystemProperty
def outside(k): return {y for x in d[k]['sup'] for y in (outside(x) if x in d else {x})}
asks={}
for k in out:
    for p in out[k]['p']:
        for t in p[3]:
            if t not in d: asks.setdefault(t,[]).append([k,p[0]])
kinds={t:[k for k in keys if t in outside(k)] for t in asks}
# TERN's general definition, notes, example and references for a property
flat=lambda x:clean(x).replace('**','').replace('\n',' ')
about={fix(k):dict(d=[flat(x) for x in v['definition']],n=[flat(x) for x in v['notes']],e=[flat(x) for x in v['example']],see=v['see'],r=[fix(x) for x in v['range']],up=v['parents'],inv=v['inverse'],old=v['deprecated'],
    l=v['label'] if v['label'] and same(v['label'])!=same(re.split('[:/#]',k)[-1]) else '',k=v['kind'],dm=v['domain'],by=v['definedBy']) for k,v in props.items()}
# Shapes that TERN doesn't attach to a class: whole ones by name, and ones for a single property
whole={k:[row(p) for p in v] for k,v in src['looseShapes'].items()}; single={x[0]:x for x in map(row,src['looseProperties'])}
js=lambda x:json.dumps(x,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
# What the prefixes on the page stand for. TERN's shapes use two addresses for schema.org, and give the http one no prefix.
prefixes={k:v for k,v in sorted({**src['prefixes'],'schema':'http://schema.org/'}.items()) if re.search(rf'(?<![\w-]){k}:\w',js([out,about,whole,single]))}
html=Path(__file__).with_name('page.src.html').read_text(encoding='utf-8').replace('/*DATA*/null',js(out)).replace('/*ABOUT*/null',js(about)).replace('/*WHOLE*/null',js(whole)).replace('/*SINGLE*/null',js(single)).replace('/*OTHER*/null',js(src['otherShapes'])).replace('/*SUMMARY*/null',js(' '.join(Path(__file__).with_name('summary.md').read_text(encoding='utf-8').split()))).replace('/*PREFIXES*/null',js(prefixes)).replace('/*KINDS*/null',js({t:[v,asks[t]] for t,v in kinds.items() if v}))
long=lambda x:(lambda v:f'{v.day} {v:%B %Y}')(date.fromisoformat(x)); listed=lambda a:', '.join(a[:-1])+' and '+a[-1] if len(a)>1 else ''.join(a)
bare=[k for k in keys if not d[k]['shape']]
name=lambda k:f'<code>{k.removeprefix("tern:")}</code>'
html=html.replace('<!--VERSION-->',src['version']).replace('<!--DATE-->',long(source['date'])).replace('<!--COMMIT-->',source['commit']).replace('/*NAMES*/null',js(source['diagrams']))
html=html.replace('<!--N-->',str(len(keys))).replace('<!--LOOSE-->',f" TERN has shapes named {listed([f'<code>{x}</code>' for x in whole])}, but they don’t say which class they apply to." if whole else '').replace('/*UNUSED*/null',js(src['unusedProperties']))
html=html.replace('<!--BARE-->',', '.join(map(name,bare))).replace('<!--BARECOUNT-->',str(len(bare)))
# shapes for a property that is nowhere else on the page
absent=[f'<code>{x}</code>' for x in single if x not in about and not any(x==p[0] for v in out.values() for p in v['p'])]
html=html.replace('<!--ABSENT-->',f" No class uses its shapes for {listed(absent)}." if absent else '')
rest=', and '.join(f'<code>{f}</code>, which has its own rules for {listed(list(map(name,v)))}' for f,v in sorted(src['otherShapes'].items(),reverse=True) if v)
html=html.replace('<!--OTHER-->',f' TERN’s separate shapes files for these classes are left out: {rest}.' if rest else '')
w=src['ontology']; esc=lambda x:x.replace('&','&amp;').replace('<','&lt;').replace('"','&quot;')
say=lambda lead,v:f'{lead} {esc(v)}. ' if v else ''
parts=[esc(w['definition']),esc(w['provenance']),say('Created by',listed(w['creators']))+say('Contributors:',listed(w['contributors']))+say('Published by',listed(w['publisher'])),
    say('Created on',w['created'] and long(w['created']))+say('Last changed, says the file itself, on',w['modified'] and long(w['modified']))]
if w['imports']: parts.append('It builds on (imports) '+listed([f'<a href="{esc(x)}">{esc(x)}</a>' if x.startswith(('http://','https://')) else esc(x) for x in w['imports']])+'.')
html=html.replace('<!--ONTOLOGY-->',''.join(f'<p>{x.strip()}</p>' for x in parts if x))
(Path(__file__).parent.parent/'index.html').write_text(html,encoding='utf-8'); print(len(out),sum(len(v['p']) for v in out.values()),len(html))
