"""시험용: 시작 아이템 3개(손전등·라디오·목걸이)를 메모 정의로 바꾼 ISO. python notetest.py 메모1 메모2 메모3"""
import sys,os,struct;sys.path.insert(0,os.path.dirname(__file__))
import build,arc
f0,b0,E=arc.read_arc('SH');D={e[0]:e for e in E}
a=bytearray(arc.get(f0,b0,D['Inventory.arc']))
mg,cnt,ds,no,ns=struct.unpack('<4s4I',a[:20])
nm=bytes(a[no:no+ns]);idx={}
for i in range(cnt):
    e=struct.unpack('<4I',a[20+16*i:36+16*i]);idx[nm[e[0]:nm.index(b'\0',e[0])].decode()]=i
far=[]
for src,dst in zip(['Torch','Radio','Necklace'],sys.argv[1:4]):
    i=idx['CInventoryItemDef.'+src];j=idx['CInventoryItemDef.'+dst]
    a[20+16*i+4:36+16*i]=a[20+16*j+4:36+16*j]
    far.append((['CInventoryItemDef.'+src],arc.get(f0,b0,D['CInventoryItemDef.'+dst])))
far.append((['Inventory.arc'],bytes(a)))
ob=build.build
build.build=lambda s,f,out=None,extra=(),far2=(),movies={}:ob(s,f,out=os.path.join(build.ROOT,'work','test.iso'),extra=extra,far=list(far2)+far,movies={})
import inspect
_b=build.build;build.build=lambda s,f,out=None,extra=(),far=(),movies={}:_b(s,f,extra=extra,far2=far)
build.full()
