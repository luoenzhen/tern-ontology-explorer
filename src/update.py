"""Check TERN's files for changes, and rebuild the page if there are any.

Usage: python src/update.py [summary file]

Gets tern.ttl and tern.shapes.ttl from TERN's repository with git, runs extract.py and build.py, and prints what changed.
Then check.py makes sure that the page says what the files say. The daily GitHub Action runs this. It changes nothing when
TERN's classes, properties and rules are the same, and fails if the page is wrong all the same.
"""
import json,subprocess,sys,tempfile
from pathlib import Path
here=Path(__file__).parent; onto=here/'onto.json'; source=here/'source.json'
REPO='https://github.com/ternaustralia/ontology_tern'
FILES='docs/tern.ttl','docs/tern.shapes.ttl'
OTHER='docs/dcat-shapes.ttl','docs/tern.ecoplots.shapes.ttl'   # only to say which classes they have rules for
def compare(a,b):
    """Say in words how the ontology in b differs from a: first tern.ttl, then the shapes."""
    lines=[]; A,B=a['classes'],b['classes']
    def fields(where,x,y,names):
        for f,name in names.items():
            if x.get(f)!=y.get(f): lines.append(f'- {where}: {name} changed'+(f' from {x.get(f)} to {y.get(f)}' if f in ('t','min','max','k','st','range','deprecated','status','shape') else ''))
    for k in sorted(B.keys()-A.keys()): lines.append(f'- New class: `{k}`')
    for k in sorted(A.keys()-B.keys()): lines.append(f'- Class removed: `{k}`')
    for k in sorted(A.keys()&B.keys()):
        fields(f'`{k}`',A[k],B[k],dict(df='definition',label='label',sup='parent classes',status='status',deprecated='deprecated',note='note',editorial='editorial note',ex='example',see='references'))
    P,Q=a['properties'],b['properties']
    for k in sorted(Q.keys()-P.keys()): lines.append(f'- New property: `{k}`')
    for k in sorted(P.keys()-Q.keys()): lines.append(f'- Property removed: `{k}`')
    for k in sorted(P.keys()&Q.keys()):
        fields(f'`{k}`',P[k],Q[k],dict(definition='definition',label='label',kind='kind of property',definedBy='where it is defined',range='what it links to (range)',domain='domain',parents='parent properties',inverse='inverse',deprecated='deprecated',notes='notes',example='example',see='references'))
    for k in sorted(A.keys()&B.keys()):
        fields(f'Shape of `{k}`',A[k],B[k],dict(shape='whether it has a shape',shapeStatus='status',shapeText='description',rules='extra rules'))
    for k in sorted(B):
        p,q=({x['p']:x for x in y.get(k,{}).get('props',[])} for y in (A,B))
        for x in sorted(q.keys()-p.keys()): lines.append(f'- Shape of `{k}`: now uses `{x}`')
        for x in sorted(p.keys()-q.keys()): lines.append(f'- Shape of `{k}`: no longer uses `{x}`')
        for x in sorted(p.keys()&q.keys()):
            fields(f'Shape of `{k}`, `{x}`',p[x],q[x],dict(t='value type',min='minimum',max='maximum',d='description',k='kind of value',allowed='allowed values',st='status',note='note',message='rule in words'))
    for f,name in dict(prefixes='What the prefixes stand for',ontology='What TERN says about the ontology itself',looseShapes='A shape that is not attached to a class',looseProperties='A property shape that no class uses',otherShapes='Which classes the other shapes files have rules for').items():
        if a.get(f)!=b.get(f): lines.append(f'- {name}: changed')
    for k in sorted(set(b.get('strayShapes',[]))-set(a.get('strayShapes',[]))): lines.append(f'- The shapes have rules for `{k}`, which `tern.ttl` doesn\'t define, so it is not on the map')
    for f,now in b.get('statements',{}).items():
        new=sorted(set(now)-set(a.get('statements',{}).get(f,now)))
        if new: lines.append(f"- `{f}` has kinds of statement that it didn't have before: {', '.join(f'`{x}`' for x in new)}. The page may not show them yet, so check `src/extract.py`.")
    return lines or (['- A change that this summary does not describe'] if a!=b else [])
def reread(a,b):
    """The classes that the summary names and that changed, or got or lost a kind. It is written by hand, so it may need a change too."""
    A,B=a['classes'],b['classes']; summary=(here/'summary.md').read_text(encoding='utf-8'); hit=set()
    for k in {**A,**B}:
        x,y=A.get(k,{}),B.get(k,{})
        if x!=y: hit|={k,*(set(x.get('sup',[]))^set(y.get('sup',[])))}
    return sorted(k for k in hit if f"`{k.split(':')[-1]}`" in summary)
def main():
    old=json.loads(onto.read_text()); before=json.loads(source.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        repo,data=Path(tmp)/'repo',Path(tmp)/'data'; data.mkdir()
        subprocess.run(['git','clone','--quiet','--filter=blob:none','--no-checkout',REPO,repo],check=True)
        git=lambda *a:subprocess.run(['git','-C',repo,*a],check=True,capture_output=True).stdout
        for f in FILES: (data/Path(f).name).write_bytes(git('show',f'HEAD:{f}'))
        there=git('ls-tree','--name-only','HEAD','docs/').decode().splitlines()
        for f in OTHER:
            if f in there: (data/Path(f).name).write_bytes(git('show',f'HEAD:{f}'))
        commit,date=git('log','-1','--format=%H %cs','--',*FILES).decode().split()
        diagrams=sorted(Path(x).stem for x in git('ls-tree','--name-only','HEAD','docs/diagrams/').decode().splitlines() if x.endswith('.png'))
        subprocess.run([sys.executable,here/'extract.py',data],check=True,stdout=subprocess.DEVNULL)
        new=json.loads(onto.read_text())
        lines=compare(old,new)
        if diagrams!=before['diagrams']: lines.append(f"- Diagram files are now: {', '.join(diagrams)}")
        if new['version']!=old['version']: lines.append(f"- Version is now {new['version']}, was {old['version']}")
        if again:=reread(old,new): lines.append(f"- **Please read the summary again.** `src/summary.md` is written by hand, and these classes that it names have changed: {', '.join(f'`{k}`' for k in again)}")
        if lines:
            source.write_text(json.dumps(dict(commit=commit,date=date,diagrams=diagrams),indent=1)+'\n')
            subprocess.run([sys.executable,here/'build.py'],check=True)
        check=subprocess.run([sys.executable,here/'check.py',data],capture_output=True,text=True,encoding='utf-8'); found=(check.stdout+check.stderr).strip()
    if not lines: print(f"No change in TERN's classes, properties or rules.\n{found}"); return check.returncode
    text=f"TERN changed its ontology files on {date} ([commit]({REPO}/commit/{commit})).\n\n"+'\n'.join(lines)+'\n\n'
    text+=f'{found}\n' if check.returncode==0 else f"**The rebuilt page doesn't show all of this correctly yet, so look into it before you merge.**\n\n{found}\n"
    print(text)
    if len(sys.argv)>1: Path(sys.argv[1]).write_text(text,encoding='utf-8')
if __name__=='__main__': sys.exit(main())
