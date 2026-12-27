# -*- coding: utf-8 -*-
"""Claude 三案平面：資料定義＋檢核＋輸出。純 Python，不需要 Rhino。

執行：python claude_plan.py <輸出資料夾>
輸出：claude_plan.json（給 claude_plan_to_3dm.py 用）與各案平面 PNG。
座標為各案自己的 U／V，單位 cm。rot 為逆時針角度；代理圖塊 rot=0 時正面朝 -V。
"""
import json, sys, os
from collections import deque

# 代理圖塊外框（相對基準點），來源：代理模型清單.md
P = {
 'Dining_Table_1': (-90,-35,90,35), 'Table_3': (-45,-45,45,45), 'Table_2': (-45,-45,45,45),
 'Chair_1': (-26,0,27,50), 'Chair_2': (-22,0,23,50), 'Chair_3': (-32,0,32,70), 'Chair_4': (-22,0,22,52),
 'Stool_1': (-22,-22,22,22), 'Stool_2': (-22,-22,22,22), 'Sofa_3': (0,-75,240,0), 'Sofa_2': (0,-75,160,0),
 'Bed_5': (0,-188,182,0), 'REF_2': (0,-60,60,0), 'Washing_1': (0,-70,70,0), 'Dryer_1': (0,-80,70,0),
 'Toilet_1': (-20,-70,20,0), 'Sink_1': (-28,-46,28,0), 'Pot_1': (-25,-25,25,25), 'Pot_3': (-15,-15,15,15),
 'TV_1': (-72,-8,72,-4), 'Lamp_1': (-25,-45,25,15),
 'M_01': (-34,-20,38,24), 'F_01': (-19,-18,22,17),
}
def rot_rect(r, rot, u, v):
    pts = [(r[0],r[1]),(r[2],r[3])]
    q = []
    for x,y in pts:
        q.append({0:(x,y),90:(-y,x),180:(-x,-y),270:(y,-x)}[rot])
    xs=[a[0] for a in q]; ys=[a[1] for a in q]
    return (u+min(xs), v+min(ys), u+max(xs), v+max(ys))

class Scheme:
    def __init__(s, key, title):
        s.key, s.title = key, title
        s.items, s.spaces, s.clears, s.targets, s.floors, s.marks, s.barriers = [],[],[],[],[],[],[]
        for lv in ('G','M'):
            s.solid('柱_方',(670,440,730,500),lv,'column'); s.solid('柱_圓',(1020,440,1080,500),lv,'column_round')
    def solid(s,name,r,lv='G',kind='casework',z=0,h=90):
        s.items.append(dict(name=name,rect=list(r),lv=lv,kind=kind,z=z,h=h))
    def wall(s,name,r,lv='G',z=0,h=265): s.solid(name,r,lv,'wall',z,h)
    def block(s,b,u,v,rot=0,lv='G',z=0,tag=None,kind='proxy'):
        s.items.append(dict(name=tag or b,block=b,base=[u,v],rot=rot,rect=list(rot_rect(P[b],rot,u,v)),lv=lv,kind=kind,z=z))
    def space(s,name,r,lv='G',z=0): s.spaces.append(dict(name=name,rect=list(r),lv=lv,z=z))
    def clear(s,name,r,need,lv='G',ignore=()):
        """r 是必須淨空的範圍；need 是任務書 §5 的最小值；短邊方向由呼叫端給定實際尺寸"""
        s.clears.append(dict(name=name,rect=list(r),need=need,lv=lv,ignore=list(ignore)))
    def target(s,name,u,v,lv='G',w=70): s.targets.append(dict(name=name,p=[u,v],lv=lv,w=w))
    def floor(s,name,r,z,lv='G'): s.floors.append(dict(name=name,rect=list(r),z=z,lv=lv))
    def mark(s,name,r,lv='G',kind='step',z=0): s.marks.append(dict(name=name,rect=list(r),lv=lv,kind=kind,z=z))
    def bar(s,r,lv='G'): s.barriers.append(dict(rect=list(r),lv=lv))

def chairs(s,b,pts,lv='G',z=0):
    for i,(u,v,r) in enumerate(pts): s.block(b,u,v,r,lv,z,tag='%s_%d'%(b,i+1))

# ───────────────────────── A 後牆夾層 ─────────────────────────
A = Scheme('A','後牆夾層：工作與起居沿大窗，睡眠在磚牆上層')
A.floor('主樓板',(0,0,1400,800),0); A.floor('夾層',(0,500,905,800),280,'M')
A.mark('門片',(0,360,100,460),kind='door')
A.wall('衛浴前牆_左',(0,500,195,510)); A.wall('衛浴前牆_右',(275,500,290,510)); A.wall('衛浴側牆',(280,510,290,800))
A.solid('鞋櫃',(10,465,180,500),h=110)
A.solid('淋浴',(0,700,100,800),kind='shower'); A.block('Toilet_1',155,800); A.block('Sink_1',235,800)
A.block('Washing_1',70,510,180); A.block('Dryer_1',140,510,180)
A.block('REF_2',300,800); A.solid('廚具_水槽爐具',(360,740,660,800)); A.solid('中島',(380,570,620,640))
A.block('Dining_Table_1',800,625)
chairs(A,'Chair_2',[(755,665,0),(845,665,0),(755,585,180),(845,585,180)])
A.solid('梯下儲藏',(905,715,1090,800),h=130)
A.mark('樓梯_上',(905,715,1310,800),kind='stair'); A.bar((1090,715,1310,800))
A.solid('電視櫃',(0,70,40,270),h=40); A.block('TV_1',0,170,90,z=110)
A.solid('茶几',(230,100,305,215),h=35); A.block('Sofa_3',420,290,270); A.block('Chair_3',265,265,0)
A.solid('大工作桌',(620,110,860,220),h=75)
chairs(A,'Stool_1',[(680,250,0),(800,250,0),(680,80,0),(800,80,0)])
A.solid('主要工作桌',(1050,40,1130,220),h=75); A.block('Chair_1',1125,130,90+180)
A.block('Chair_4',1040,130,90,tag='訪客椅')
A.solid('書牆',(1365,0,1400,340),h=240)
A.block('Table_2',1180,600); A.block('Chair_2',1230,600,270,tag='洽談椅_1'); A.block('Chair_2',1130,600,90,tag='洽談椅_2')
A.block('Pot_1',1370,470); A.block('Pot_3',470,30); A.block('M_01',520,390,kind='person')
A.space('玄關',(0,300,200,500)); A.space('衛浴洗衣',(0,500,290,800)); A.space('客廳',(0,0,480,300))
A.space('廚房',(290,500,680,800)); A.space('餐廳',(680,500,905,800)); A.space('工作室',(480,0,1400,300))
A.space('走道',(200,300,1400,500)); A.space('洽談',(905,500,1400,715))
A.space('臥室',(0,500,560,800),'M',280); A.space('更衣閱讀',(560,500,905,800),'M',280)
A.block('Bed_5',300,800,0,'M',280); A.solid('衣櫃',(0,540,60,800),'M','casework',280,220)
A.solid('矮書櫃',(560,765,800,800),'M','casework',280,90); A.block('Chair_3',640,600,90,'M',280,tag='閱讀椅')
A.mark('梯口',(905,715,990,800),'M','stair',280); A.block('F_01',800,640,0,'M',280,kind='person')
A.clear('主動線 走道',(200,340,1400,430),90); A.clear('入口內側',(0,360,200,460),90)
A.clear('廚房走道',(300,640,660,740),100); A.clear('冰箱前',(300,650,360,740),90)
A.clear('餐椅後（牆側）',(710,660,890,735),75,ignore=['Chair_2']); A.clear('餐椅後（走道側）',(710,515,890,590),75,ignore=['Chair_2'])
A.clear('沙發－茶几',(305,100,345,215),40); A.clear('工作椅後方',(1130,60,1365,200),90,ignore=['Chair_1'])
A.clear('馬桶前方',(135,670,175,730),60); A.clear('洗衣機前方',(0,590,140,680),90)
A.clear('大工作桌右側',(860,110,950,220),70); A.clear('梯腳平台',(1310,700,1400,800),85)
A.clear('床左側',(240,612,300,800),60,'M'); A.clear('床右側',(482,612,542,800),60,'M')
A.clear('床尾',(300,500,482,612),70,'M'); A.clear('衣櫃前',(60,540,150,800),90,'M')
for n,u,v in [('客廳',190,160),('廚房',480,690),('餐廳',700,530),('工作椅',1250,130),('洽談',1180,520),('梯腳',1355,750),('衛浴',235,600)]: A.target(n,u,v)
for n,u,v in [('床左',250,560),('床右',520,560),('衣櫃前',110,650)]: A.target(n,u,v,'M')

# ───────────────────────── B 屋中屋 ─────────────────────────
B = Scheme('B','屋中屋：服務核獨立於中央，睡眠在核上，四周環繞')
B.floor('主樓板',(0,0,1400,800),0); B.floor('夾層',(400,390,920,700),280,'M'); B.floor('梯口平台',(920,605,1010,700),280,'M')
B.mark('門片',(0,360,100,460),kind='door')
B.wall('核_前牆',(400,390,920,400)); B.wall('核_左牆',(400,400,410,690)); B.wall('核_右牆',(910,400,920,690))
B.wall('核_後牆_1',(400,690,560,700)); B.wall('核_後牆_2',(640,690,775,700)); B.wall('核_後牆_3',(855,690,920,700))
B.wall('核_隔間',(660,400,670,690))
B.solid('玄關收納牆',(365,400,400,630),h=240)
B.solid('淋浴',(410,400,510,500),kind='shower'); B.block('Toilet_1',410,580,90); B.block('Sink_1',660,480,270)
B.block('Washing_1',840,400,180); B.block('Dryer_1',910,400,180); B.solid('儲藏架',(870,500,910,690),h=200)
B.block('REF_2',0,800); B.solid('廚具_水槽爐具',(60,740,290,800)); B.solid('中島吧檯',(90,570,270,640))
chairs(B,'Stool_2',[(135,545,0),(225,545,0)])
B.block('Table_3',180,175); chairs(B,'Chair_2',[(180,215,0),(180,135,180),(220,175,270),(140,175,90)])
B.block('Sofa_3',540,385,0); B.solid('茶几',(605,205,715,265),h=35); B.block('Chair_3',770,235,270); B.block('Chair_3',530,235,90)
B.mark('樓梯_上',(925,230,1010,605),kind='stair'); B.bar((925,230,1010,605))
B.solid('主要工作桌',(1130,130,1310,210),h=75); B.block('Chair_1',1220,200,0)
B.solid('大工作桌',(1150,420,1260,660),h=75)
chairs(B,'Stool_1',[(1125,480,0),(1125,600,0),(1290,480,0),(1290,600,0)])
B.solid('書牆',(1365,280,1400,800),h=240); B.solid('樣品櫃',(1100,755,1350,800),h=110)
B.block('Chair_4',1110,300,90,tag='訪客椅'); B.block('Pot_1',1370,30); B.block('Pot_3',470,370); B.block('M_01',350,300,kind='person')
B.space('玄關',(0,340,400,500)); B.space('廚房',(0,500,400,800)); B.space('餐廳',(0,0,400,340)); B.space('客廳',(400,0,920,390))
B.space('衛浴',(400,390,670,700)); B.space('洗衣儲藏',(670,390,920,700)); B.space('磚牆廊道',(400,700,1010,800))
B.space('工作室',(1010,0,1400,800)); B.space('臥室',(400,390,920,700),'M',280)
B.block('Bed_5',410,454,90,'M',280); B.solid('衣櫃',(740,390,900,450),'M','casework',280,220)
B.solid('床頭矮櫃',(400,390,440,450),'M','casework',280,50)
B.mark('梯口',(925,520,1010,605),'M','stair',280); B.block('F_01',860,560,0,'M',280,kind='person')
B.clear('入口內側',(0,360,300,460),90); B.clear('廚房走道',(0,640,290,740),100); B.clear('冰箱前',(0,650,60,740),90)
B.clear('中島－收納牆',(270,500,360,630),90); B.clear('磚牆廊道',(400,700,1090,790),90)
B.clear('沙發－茶几',(605,265,715,310),40); B.clear('窗邊動線',(300,0,1100,90),90)
B.clear('工作椅後方',(1130,250,1310,340),90); B.clear('梯腳平台',(925,140,1010,230),85)
B.clear('大桌右側（書牆前）',(1260,420,1365,660),70,ignore=['Stool_1']); B.clear('大桌後方',(1150,660,1260,740),70)
B.clear('大桌左側',(1080,420,1150,660),70,ignore=['Stool_1'])
B.clear('餐椅後_上',(157,220,203,295),75,ignore=['Chair_2']); B.clear('餐椅後_下',(157,55,203,130),75,ignore=['Chair_2'])
B.clear('餐椅後_右',(225,152,300,198),75,ignore=['Chair_2']); B.clear('餐椅後_左',(60,152,135,198),75,ignore=['Chair_2'])
B.clear('馬桶前方',(480,560,540,600),60); B.clear('洗衣機前方',(770,480,865,570),90)
B.clear('床左側',(440,390,598,454),60,'M'); B.clear('床右側',(410,636,598,700),60,'M'); B.clear('床尾',(598,454,668,636),70,'M')
B.clear('衣櫃前',(740,450,900,540),90,'M')
for n,u,v in [('廚房',200,690),('餐廳',330,100),('客廳',660,150),('廊道',700,750),('工作椅',1220,300),('梯腳',967,180),('衛浴',600,620),('洗衣',810,620),('樣品櫃',1200,705)]: B.target(n,u,v)
for n,u,v in [('床右',560,668),('衣櫃前',800,500)]: B.target(n,u,v,'M',60)

# ───────────────────────── C 三階地景 ─────────────────────────
C = Scheme('C','三階地景：工作 0 → 起居 +36 → 睡眠 +72，窗邊保留平地光廊')
C.floor('主樓板',(0,0,1400,800),0); C.floor('起居台',(520,120,930,800),36); C.floor('睡眠台',(930,120,1400,800),72)
C.mark('門片',(0,360,100,460),kind='door')
C.mark('踏階_1',(490,330,520,470),kind='step',z=18); C.mark('踏階_2',(900,330,930,430),kind='step',z=54)
C.bar((515,120,523,330)); C.bar((515,470,523,800)); C.bar((520,116,1400,124)); C.bar((926,120,934,330)); C.bar((926,430,934,800))
C.solid('書牆',(0,0,35,340),h=240); C.solid('主要工作桌',(200,60,280,240),h=75); C.block('Chair_1',205,150,90)
C.block('Chair_4',290,150,270,tag='訪客椅'); C.solid('玄關櫃',(0,480,35,760),h=110)
C.solid('大工作桌',(130,570,370,680),h=75); chairs(C,'Stool_1',[(190,545,0),(310,545,0),(190,705,0),(310,705,0)])
C.solid('樣品架',(40,765,490,800),h=240)
C.block('REF_2',530,800,z=36); C.solid('廚具_水槽爐具',(590,740,920,800),z=36); C.solid('備餐檯',(530,570,650,640),z=36)
C.block('Dining_Table_1',820,550,90,z=36); chairs(C,'Chair_2',[(860,505,270),(860,595,270),(780,570,90)],z=36)
C.block('Sofa_3',605,330,0,z=36); C.solid('茶几',(670,155,780,215),z=36,h=35); C.block('Chair_3',600,185,90,z=36)
C.wall('衛浴前牆_1',(930,580,970,590),z=72,h=300); C.wall('衛浴前牆_2',(1050,580,1270,590),z=72,h=300); C.wall('衛浴前牆_3',(1350,580,1400,590),z=72,h=300)
C.wall('衛浴左牆',(930,590,940,800),z=72,h=300); C.wall('衛浴隔間',(1230,590,1240,800),z=72,h=300)
C.solid('淋浴',(1130,700,1230,800),z=72,kind='shower'); C.block('Toilet_1',1080,800,z=72); C.block('Sink_1',985,800,z=72)
C.block('Washing_1',1250,800,z=72); C.block('Dryer_1',1320,800,z=72)
C.solid('衣櫃屏',(1060,180,1120,430),z=72,h=240); C.wall('臥室屏',(1060,124,1070,180),z=72,h=240)
C.block('Bed_5',1400,420,270,z=72); C.solid('窗前矮櫃',(1130,124,1390,159),z=72,h=90)
C.block('Pot_1',1360,60); C.block('Pot_3',540,30); C.block('M_01',440,280,kind='person'); C.block('F_01',840,385,z=36,kind='person')
C.space('玄關',(0,340,490,480)); C.space('工作室',(0,0,520,340)); C.space('模型工坊',(0,480,490,800))
C.space('光廊',(520,0,1400,120)); C.space('客廳',(520,120,930,440),z=36); C.space('餐廚',(520,440,930,800),z=36)
C.space('過道',(930,120,1060,580),z=72); C.space('臥室',(1060,120,1400,580),z=72)
C.space('衛浴',(930,580,1240,800),z=72); C.space('洗衣儲藏',(1240,580,1400,800),z=72)
C.clear('入口內側',(0,360,490,460),90); C.clear('工作椅後方',(35,120,150,180),90); C.clear('大桌前',(130,470,370,523),50)
C.clear('大桌後方',(130,680,370,765),70,ignore=['Stool_1']); C.clear('玄關櫃前',(35,480,125,760),90)
C.clear('主動線 起居台',(520,335,900,430),90,ignore=['F_01']); C.clear('光廊',(520,0,1300,115),90,ignore=['Pot_3'])
C.clear('廚房走道',(530,640,920,740),100); C.clear('冰箱前',(530,650,590,740),90)
C.clear('餐椅後_右',(855,482,930,618),75,ignore=['Chair_2']); C.clear('餐椅後_左',(710,547,785,593),75,ignore=['Chair_2'])
C.clear('沙發－茶几',(670,215,780,255),40); C.clear('過道',(934,180,1060,430),90); C.clear('圓柱左側',(934,430,1020,580),80); C.clear('柱後通道',(1020,500,1090,578),70)
C.clear('床左側',(1212,175,1400,238),60); C.clear('床右側',(1212,420,1400,490),60); C.clear('床尾／衣櫃前',(1120,180,1212,430),90)
C.clear('馬桶前方',(1060,670,1100,730),60); C.clear('洗衣機前方',(1250,630,1390,720),90)
for n,u,v in [('工作椅',90,150),('大桌',250,500),('光廊末端',1280,60),('客廳',860,200),('廚房',750,690),('過道',1010,300),('衛浴',1010,650),('床邊',1300,500),('衣櫃前',1165,300),('洗衣',1310,650)]: C.target(n,u,v)

SCHEMES=[A,B,C]
def hit(a,b,e=0.5): return min(a[2],b[2])-max(a[0],b[0])>e and min(a[3],b[3])-max(a[1],b[1])>e
PAIR_OK=[('Chair','桌'),('Chair','Table'),('Stool','桌'),('Stool','檯'),('椅','桌'),('椅','Table'),('TV','電視櫃')]
def allowed(a,b):
    n1,n2=a['name'],b['name']
    return any((x in n1 and y in n2) or (x in n2 and y in n1) for x,y in PAIR_OK)
def check(s):
    out=[]; fails=0
    def rep(ok,t):
        nonlocal fails
        fails+=not ok; out.append(('通過 ' if ok else '不符 ')+t)
    haveM=any(f['lv']=='M' for f in s.floors)
    items=[i for i in s.items if i['lv']=='G' or haveM]
    n=0
    for i,a in enumerate(items):
        r=a['rect']
        if r[0]<-.5 or r[1]<-.5 or r[2]>1400.5 or r[3]>800.5: rep(False,'超出外牆：'+a['name'])
        for b in items[i+1:]:
            if a['lv']==b['lv'] and hit(r,b['rect']) and not allowed(a,b): n+=1; rep(False,'碰撞：%s × %s'%(a['name'],b['name']))
        for m in s.marks:
            if m['lv']==a['lv'] and m['kind'] in('door','stair','step') and hit(r,m['rect']) and '梯下' not in a['name']: n+=1; rep(False,'擋到%s：%s'%(m['name'],a['name']))
    if not n: rep(True,'無碰撞、不擋門與樓梯')
    if haveM:
        fl=[f['rect'] for f in s.floors if f['lv']=='M']
        for a in items:
            if a['lv']=='M' and 'column' not in a['kind']:
                r=a['rect']; ok=any(r[0]>=f[0]-.5 and r[1]>=f[1]-.5 and r[2]<=f[2]+.5 and r[3]<=f[3]+.5 for f in fl)
                if not ok: rep(False,'超出夾層：'+a['name'])
    for c in s.clears:
        d=(c['rect'][2]-c['rect'][0],c['rect'][3]-c['rect'][1])
        if max(d)<c['need']-.5: rep(False,'%s 範圍 %d×%d，小於需要的 %d'%(c['name'],d[0],d[1],c['need']))
        elif min(d)<c['need']-.5: print('  人工確認方向 %s-%s：%d×%d，需 %d'%(s.key,c['name'],d[0],d[1],c['need']))
        bad=[a['name'] for a in items if a['lv']==c['lv'] and a['kind']!='person' and hit(c['rect'],a['rect']) and not any(a['name'].startswith(g) for g in c['ignore'])]
        rep(not bad,'%s（需 %d）'%(c['name'],c['need'])+('' if not bad else '：被 %s 佔用'%'、'.join(bad)))
    # 走得到：以 70 寬的人形外框做格點搜尋
    G=5
    for lv in ('G','M') if haveM else ('G',):
        tg=[t for t in s.targets if t['lv']==lv]
        for w in sorted({t['w'] for t in tg}):
            obs=[a['rect'] for a in items if a['lv']==lv and a['kind']!='person']+[b['rect'] for b in s.barriers if b['lv']==lv]
            hw=w/2-1
            fl=[f['rect'] for f in s.floors if f['lv']==lv]
            def free(u,v):
                if not any(f[0]<=u<=f[2] and f[1]<=v<=f[3] for f in fl): return False
                if u<hw or v<hw or u>1400-hw or v>800-hw: return False
                return not any(u+hw>r[0] and u-hw<r[2] and v+hw>r[1] and v-hw<r[3] for r in obs)
            st=(50,410) if lv=='G' else ((865,757) if s.key=='A' else (960,650))
            st=(round(st[0]/G),round(st[1]/G)); seen={st}; q=deque([st])
            while q:
                x,y=q.popleft()
                for d in ((1,0),(-1,0),(0,1),(0,-1)):
                    k=(x+d[0],y+d[1])
                    if k not in seen and free(k[0]*G,k[1]*G): seen.add(k); q.append(k)
            for t in tg:
                if t['w']!=w: continue
                ok=any(abs(x*G-t['p'][0])<=20 and abs(y*G-t['p'][1])<=20 for x,y in seen)
                rep(ok,'%s走得到（通行寬 %d）：%s'%('夾層' if lv=='M' else '',w,t['name']))
    return out,fails
def draw(s,path):
    from PIL import Image,ImageDraw,ImageFont
    haveM=any(f['lv']=='M' for f in s.floors); K=1.0; M=60
    lvs=['G','M'] if haveM else ['G']; H=int(800*K+2*M+30)
    im=Image.new('RGB',(int(1400*K+2*M),H*len(lvs)+40),'white'); d=ImageDraw.Draw(im)
    F=lambda n: ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',n)
    d.text((M,10),'方案 %s　%s'%(s.key,s.title),fill='black',font=F(24))
    col={'wall':(70,70,70),'casework':(214,186,150),'proxy':(200,215,232),'person':(240,150,120),'column':(40,40,40),'column_round':(40,40,40),'shower':(180,225,225)}
    for n,lv in enumerate(lvs):
        oy=40+n*H; X=lambda u:M+u*K; Y=lambda v:oy+M+(800-v)*K
        R=lambda r:[X(r[0]),Y(r[3]),X(r[2]),Y(r[1])]
        d.text((M,oy+4),'夾層 +280' if lv=='M' else '地面層（下方為大窗側）',fill=(90,90,90),font=F(18))
        d.rectangle(R((-25,-25,1425,825)),fill=(120,120,120)); d.rectangle(R((-25,800,1425,825)),fill=(165,85,65))
        d.rectangle(R((0,0,1400,800)),fill='white' if lv=='G' else (238,238,238))
        for f in s.floors:
            if f['lv']==lv: d.rectangle(R(f['rect']),fill={0:(250,250,248),36:(247,240,226),72:(240,227,205),280:(247,240,226)}[f['z']],outline=(150,130,100),width=2)
        for u in (60,280,500,720,940,1160): d.rectangle(R((u,-25,u+180,0)),fill=(170,215,240))
        d.rectangle(R((-25,360,0,460)),fill='white')
        for m in s.marks:
            if m['lv']!=lv: continue
            r=m['rect']
            if m['kind']=='door': d.arc([X(r[0])-100,Y(r[1])-100,X(r[0])+100,Y(r[1])+100],270,360,fill=(120,120,120)); d.line([X(0),Y(360),X(100),Y(360)],fill=(120,120,120),width=3)
            else:
                d.rectangle(R(r),outline=(110,110,110),fill=(232,232,232))
                if m['kind']=='stair':
                    L=r[2]-r[0]>r[3]-r[1]; a,b=(r[0],r[2]) if L else (r[1],r[3]); t=a
                    while t<b:
                        d.line([X(t),Y(r[1]),X(t),Y(r[3])] if L else [X(r[0]),Y(t),X(r[2]),Y(t)],fill=(140,140,140)); t+=27 if L else 25
        for a in s.items:
            if a['lv']!=lv: continue
            r=R(a['rect']); c=col[a['kind']]
            (d.ellipse if a['kind'] in('column_round','person') else d.rectangle)(r,fill=c,outline=(90,90,90))
            if a['kind'] in('casework','shower') or a['name'].startswith(('Sofa','Bed','Dining','REF','Wash','Dryer')):
                t=a['name'].replace('Sofa_3','沙發').replace('Bed_5','雙人床').replace('Dining_Table_1','餐桌').replace('REF_2','冰箱').replace('Washing_1','洗衣').replace('Dryer_1','烘衣')
                f=F(13); w=d.textlength(t,font=f)
                if w<=r[2]-r[0]: d.text(((r[0]+r[2]-w)/2,(r[1]+r[3])/2-9),t,fill='black',font=f)
                else:
                    for k,ch in enumerate(t[:int((r[3]-r[1])//14)]): d.text(((r[0]+r[2])/2-6,r[1]+2+k*14),ch,fill='black',font=f)
        for p in s.spaces:
            if p['lv']==lv:
                t=p['name']+('' if p['z'] in(0,280) else ' +%d'%p['z']); f=F(17); w=d.textlength(t,font=f)+6; pr=p['rect']
                blk=[a['rect'] for a in s.items if a['lv']==lv]+[m['rect'] for m in s.marks if m['lv']==lv]
                c=[(u,v) for v in range(int(pr[1])+4,int(pr[3])-24,6) for u in range(int(pr[0])+4,int(pr[2]-w)-2,6) if not any(hit((u-2,v-2,u+w,v+24),b,0) for b in blk)]
                cu,cv=(pr[0]+pr[2]-w)/2,(pr[1]+pr[3])/2-11
                u,v=min(c,key=lambda q:(q[0]-cu)**2+(q[1]-cv)**2) if c else (pr[0]+5,pr[3]-26)
                d.text((X(u),Y(v+22)),t,fill=(190,40,40),font=f)
    im.save(path)
if __name__=='__main__':
    od=sys.argv[1]; os.makedirs(od,exist_ok=True); tot=0
    for s in SCHEMES:
        o,f=check(s); tot+=f; print('== %s：%d 項通過，%d 項不符'%(s.key,len(o)-f,f)); print('\n'.join(x for x in o if x.startswith('不符')))
        draw(s,os.path.join(od,'Claude_%s_平面.png'%s.key))
    json.dump([{k:getattr(s,k) for k in('key','title','items','spaces','floors','marks')} for s in SCHEMES],open(os.path.join(od,'claude_plan.json'),'w',encoding='utf-8'),ensure_ascii=False)
    sys.exit(1 if tot else 0)
