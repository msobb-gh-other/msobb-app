import os,sys,json,base64,hashlib,re,time,urllib.request,urllib.error,urllib.parse
T=os.environ['TOK']; WR=os.environ.get('WR')=='1'; ORG='msobb-alpha-mti1'; P='MSOBB-GH-v'; D='https://dev.azure.com/%s/%s/_apis/'%(ORG,P); BID=os.environ['BUILD_BUILDID']
CFG=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'h888.json'))) if len(sys.argv)<2 else json.loads(sys.argv[1]); FP,MARK=CFG['fp'],CFG['mark']
def o(*a): print('H888',*a,flush=True)
def part(v):
    try: return json.loads(base64.urlsafe_b64decode(v+'='*(-len(v)%4)))
    except Exception: return None
sg=T.split('.'); c=next((z for z in (part(v) for v in sg[1:2]) if isinstance(z,dict)),None); hd=part(sg[0])
o('a token-segments',len(sg),'segment-lengths',[len(v) for v in sg],'header-names',sorted(hd) if isinstance(hd,dict) else None,'alg',(hd or {}).get('alg') if isinstance(hd,dict) else None,'claims-readable',c is not None)
if c is not None:
    o('a claim-names',sorted(c)); x=c.get('xms_attr')
    if isinstance(x,str): x=json.loads(x)
    x=x or {}
    if len(x)==1 and isinstance(next(iter(x.values())),dict): x=next(iter(x.values()))
    o('a xms_attr-names',sorted(x),'pcc-present','pcc' in x or 'pcc' in c,'repoIds-present','repoIds' in x)
    o('a scope',x.get('ado_scp') or c.get('scp'))
class N(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): return None
op=urllib.request.build_opener(N)
def q(n,m,u,b=None,api=None):
    time.sleep(1)
    h={'Authorization':'Bearer '+T,'Accept':'application/json'+(';api-version='+api if api else '')}
    if b is not None: h['Content-Type']='application/json'
    r=urllib.request.Request(u,method=m,data=None if b is None else json.dumps(b).encode(),headers=h)
    try: f=op.open(r,timeout=40)
    except urllib.error.HTTPError as e: f=e
    s=f.code if hasattr(f,'code') else f.status; t=f.read(200000).decode('utf8','replace')
    o(n,m,urllib.parse.urlsplit(u).hostname,'status',s,'activity',f.headers.get('ActivityId'),'type',(f.headers.get('Content-Type') or '')[:40],'len',len(t),'sha256',hashlib.sha256(t.encode()).hexdigest()[:16],'redirect-host',urllib.parse.urlsplit(f.headers.get('Location') or '').hostname)
    try: j=json.loads(t)
    except Exception: j=None
    if s>=400: o(n,'message',re.sub(r'https?://\S+','[url]',str((j or {}).get('message') if isinstance(j,dict) else re.sub(r'<[^>]+>',' ',t[:200])))[:300])
    if s==429 or s>=500: o('STOP',n,s); sys.exit(1)
    return s,j,t
ONLYC=os.environ.get('ONLYC')=='1'
# d0 private Git file
if not ONLYC: q('d0 private-git-file','GET',D+'git/repositories/msobb-r46-self/items?path=/r46/deploy.sh&api-version=7.1')
# b own build
if WR:
    s,j,t=q('b0 tag-own-build','PUT',D+f'build/builds/{BID}/tags/msobb-h888?api-version=7.1')
    if s==200:
        q('b1 patch-own-branch','PATCH',D+f'build/builds/{BID}?api-version=7.1',{'sourceBranch':'refs/heads/main'})
if not ONLYC: s,j,t=q('b2 read-own-build','GET',D+f'build/builds/{BID}?api-version=7.1')
if not ONLYC and s==200 and j: o('b2 sourceBranch',j.get('sourceBranch'),'reason',j.get('reason'),'tags',j.get('tags'))
# c cache lookup
s,j,t=q('c cache-lookup','POST',f'https://artifacts.dev.azure.com/{ORG}/_apis/pipelinecache/cache',[{'segments':FP.split('|')}],api='7.2-preview.2')
if isinstance(j,dict): o('c keys',sorted(j),'fingerprint-same',all(x in t for x in FP.split('|')),'scope',j.get('scope') or j.get('Scope'),'missed',j.get('missedScopes'))
elif s==204 or t in ('','null'): o('c empty answer')
if ONLYC: o('END'); sys.exit(0)
# d test runs
s,j,t=q('d1 test-runs','GET',D+'test/runs?$top=20&api-version=7.1')
rid=None
if s==200 and j:
    v=j.get('value',[]); o('d1 runs',[(r['id'],r['name']) for r in v]); rid=next((r['id'] for r in v if r['name']=='msobb-h888-b-tests'),None)
if rid:
    s,j,t=q('d2 attachment-list','GET',D+f'test/Runs/{rid}/attachments?api-version=7.1-preview.1')
    v=(j or {}).get('value',[]) if s==200 else []; o('d2 attachments',[(a.get('id'),a.get('fileName')) for a in v])
    if v:
        s,j,t=q('d3 attachment','GET',D+f"test/Runs/{rid}/attachments/{v[0]['id']}?api-version=7.1-preview.1"); o('d3 marker-in-answer',MARK in t)
# e other hosts
s,j,t=q('e1 code-search','POST',f'https://almsearch.dev.azure.com/{ORG}/{P}/_apis/search/codesearchresults?api-version=7.1',{'searchText':'msobb','$skip':0,'$top':1,'filters':{'Project':[P]},'includeFacets':False}); o('e1 count',(j or {}).get('count') if isinstance(j,dict) else None)
s,j,t=q('e2 release','GET',f'https://vsrm.dev.azure.com/{ORG}/{P}/_apis/release/definitions?$top=1&api-version=7.1'); o('e2 count',(j or {}).get('count') if isinstance(j,dict) else None)
s,j,t=q('e3 feeds','GET',f'https://feeds.dev.azure.com/{ORG}/_apis/packaging/feeds?api-version=7.1-preview.1'); o('e3 count',(j or {}).get('count') if isinstance(j,dict) else None)
s,j,t=q('e4 analytics','GET',f'https://analytics.dev.azure.com/{ORG}/{P}/_odata/v4.0-preview/Pipelines?$select=PipelineName&$top=1'); o('e4 rows',len(j.get('value',[])) if isinstance(j,dict) else None)
o('END')
