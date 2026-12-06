"""Fetch only the immutable, public TECH subtree for local release verification.

The main platform is never checked out or modified. Downloaded blobs are
verified against Git object identities before entering the local build tree.
"""
import concurrent.futures,hashlib,json,re,urllib.request
from pathlib import Path,PurePosixPath
release=json.loads(Path('release.json').read_text());sha=release['source_commit']
if not re.fullmatch('[a-f0-9]{40}',sha):raise SystemExit('Immutable source SHA required.')
repo='omer87h-ctrl/brzoilokalno-website'
req=urllib.request.Request('https://api.github.com/repos/'+repo+'/git/trees/'+sha+'?recursive=1',headers={'User-Agent':'CLEA-owner-master-audit'})
with urllib.request.urlopen(req,timeout=20) as r:tree=json.load(r)
rows=[x for x in tree['tree'] if x['type']=='blob' and x['path'].startswith('tech/')]
if tree.get('truncated') or sum(x.get('size',0) for x in rows)>8*1024*1024:raise SystemExit('Source inventory exceeds reviewed local budget.')
def fetch(row):
    relative=PurePosixPath(row['path'])
    if '..' in relative.parts or relative.is_absolute() or row.get('size',0)>1024*1024:raise ValueError('Invalid source path or blob size.')
    target=Path('upstream')/Path(*relative.parts)
    if target.is_file():data=target.read_bytes()
    else:
        url='https://raw.githubusercontent.com/'+repo+'/'+sha+'/'+row['path']
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'CLEA-owner-master-audit'}),timeout=15) as r:data=r.read(1024*1024+1)
    identity=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if len(data)!=row['size'] or identity!=row['sha']:raise ValueError('Pinned source integrity failed: '+row['path'])
    target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():target.write_bytes(data)
    return len(data)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:sizes=list(pool.map(fetch,rows))
print(json.dumps({'format':'clea40.pinned-tech-source/1','sourceCommit':sha,'files':len(sizes),'bytes':sum(sizes),'gitBlobIntegrityVerified':True,'primaryPlatformCheckedOut':False,'primaryPlatformModified':False,'published':False}))
