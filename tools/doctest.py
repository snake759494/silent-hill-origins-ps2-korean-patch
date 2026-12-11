"""시험용: 도움말 그림 12장 자리에 문서 그림(n4)을 넣은 ISO를 만든다. python doctest.py k"""
import sys,os,pickle;sys.path.insert(0,os.path.dirname(__file__))
import build,docs,arc
k=int(sys.argv[1]);C=os.path.join(build.ROOT,'work','docs_cache.pkl')
f0,b0,E=arc.read_arc('SH');D={e[0]:e for e in E};raw=lambda n:arc.get(f0,b0,D[n])
if os.path.exists(C): out=pickle.load(open(C,'rb'))
else: out=docs.all_docs(raw);pickle.dump(out,open(C,'wb'))
n4=[(n[0],d) for n,d in out if n[0].endswith('_n4.jpg')]
batch=n4[k*12:k*12+12];print([n for n,_ in batch])
sf=['','FRE','GER','ITA','JAP','SPA']
far=[([t for t in ['tip_%02d%s.jpg'%(i+1,x) for x in sf] if t in D],d) for i,(n,d) in enumerate(batch)]
orig=docs.all_docs;docs.all_docs=lambda r:out
ob=build.build
def nb(s,f,out=None,extra=(),far2=(),movies={},**kw):
    return ob(s,f,out=os.path.join(build.ROOT,'work','test.iso'),extra=extra,far=list(far2)+far,movies={})
build.build=lambda s,f,out=None,extra=(),far=(),movies={}:nb(s,f,extra=extra,far2=far)
build.full()
