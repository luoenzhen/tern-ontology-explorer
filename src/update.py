"""Check TERN's files for changes, and rebuild the page if there are any.

Usage: python src/update.py [summary file]

Gets tern.ttl and tern.shapes.ttl from TERN's repository with git, runs extract.py and build.py, and prints what changed.
The daily GitHub Action runs this. It changes nothing when TERN's classes, properties and rules are the same.
"""
import json,subprocess,sys,tempfile
from pathlib import Path
here=Path(__file__).parent; onto=here/'onto.json'; source=here/'source.json'
REPO='https://github.com/ternaustralia/ontology_tern'
FILES='docs/tern.ttl','docs/tern.shapes.ttl'
def compare(a,b):
    """Say in words how the classes in b differ from those in a."""
    lines=[]; A,B=a['classes'],b['classes']; on=lambda x:{k for k in x if x[k]['shape']}
    for k in sorted(on(B)-on(A)): lines.append(f'- New class with a shape: `{k}`')
    for k in sorted(on(A)-on(B)): lines.append(f'- Class no longer has a shape: `{k}`')
    for k in sorted(on(A)&on(B)):
        p,q=({x['p']:x for x in y[k]['props']} for y in (A,B))
        for x in sorted(q.keys()-p.keys()): lines.append(f'- `{k}`: new property `{x}`')
        for x in sorted(p.keys()-q.keys()): lines.append(f'- `{k}`: property removed, `{x}`')
        for x in sorted(p.keys()&q.keys()):
            names=dict(t='value type',min='minimum',max='maximum',d='description',k='kind of value',allowed='allowed values',st='status',note='note',message='rule in words')
            for f,name in names.items():
                if p[x].get(f)!=q[x].get(f): lines.append(f'- `{k}`: `{x}`, {name} changed'+(f' from {p[x].get(f)} to {q[x].get(f)}' if f in ('t','min','max','k','st') else ''))
        for f,name in dict(df='definition',sup='parent classes',status='status',rules='extra rules',note='note',ex='example',see='references').items():
            if A[k].get(f)!=B[k].get(f): lines.append(f'- `{k}`: {name} changed')
    if not lines and a!=b: lines.append('- Changes to classes without a shape, or to general property definitions')
    return lines
def main():
    old=json.loads(onto.read_text()); before=json.loads(source.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        repo,data=Path(tmp)/'repo',Path(tmp)/'data'; data.mkdir()
        subprocess.run(['git','clone','--quiet','--filter=blob:none','--no-checkout',REPO,repo],check=True)
        git=lambda *a:subprocess.run(['git','-C',repo,*a],check=True,capture_output=True).stdout
        for f in FILES: (data/Path(f).name).write_bytes(git('show',f'HEAD:{f}'))
        commit,date=git('log','-1','--format=%H %cs','--',*FILES).decode().split()
        diagrams=sorted(Path(x).stem for x in git('ls-tree','--name-only','HEAD','docs/diagrams/').decode().splitlines() if x.endswith('.png'))
        subprocess.run([sys.executable,here/'extract.py',data],check=True,stdout=subprocess.DEVNULL)
    new=json.loads(onto.read_text())
    lines=compare(old,new)
    if diagrams!=before['diagrams']: lines.append(f"- Diagram files are now: {', '.join(diagrams)}")
    if new['version']!=old['version']: lines.append(f"- Version is now {new['version']}, was {old['version']}")
    if not lines: print('No change in TERN\'s classes, properties or rules.'); return
    source.write_text(json.dumps(dict(commit=commit,date=date,diagrams=diagrams),indent=1)+'\n')
    subprocess.run([sys.executable,here/'build.py'],check=True)
    text=f"TERN changed its ontology files on {date} ([commit]({REPO}/commit/{commit})).\n\n"+'\n'.join(lines)+'\n'
    print(text)
    if len(sys.argv)>1: Path(sys.argv[1]).write_text(text)
if __name__=='__main__': main()
