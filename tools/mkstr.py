"""trans/ko_*.txt 를 원문에 적용해 Strings.KO 생성 + 사용 문자 집합 반환"""
import glob,os,sys,re
sys.path.insert(0,os.path.dirname(__file__));import strings
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def load_tr():
    tr={}
    for f in sorted(glob.glob(os.path.join(ROOT,'trans','ko_*.txt'))):
        for ln in open(f,encoding='utf-8'):
            ln=ln.rstrip('\n')
            if not ln.strip(): continue
            i,t=ln.split('\t',1);tr[int(i)]=t
    return tr
def build(src,out):
    a=strings.load(src);tr=load_tr();bad=[]
    for i,t in tr.items():
        h,s=a[i];t=strings.dec(t)
        if s.startswith('\x01\x01') and not t.startswith('\x01\x01'): t='\x01\x01'+t
        # 제어코드 개수 점검(%s 등)
        for k in ('%s','%d','%i','%.2d'):
            if s.count(k)!=t.count(k): bad.append((i,k))
        a[i]=(h,t)
    strings.save(out,a)
    chars=set(c for h,s in a for c in s if ord(c)>=0x80)
    return chars,bad,len(tr)
if __name__=='__main__':
    chars,bad,n=build(sys.argv[1],sys.argv[2]);print('번역',n,'문자',len(chars),'점검',bad)
    open(sys.argv[3],'w',encoding='utf-8').write(''.join(sorted(chars)))
