# -*- coding: utf-8 -*-
"""把 claude_plan.json 的平面寫成新的 QTY_AI_Claude.3dm。

在 Rhino 的 run_python 內執行，先設定 SCRIPT_DIR（本檔所在資料夾）再 exec 本檔。
只在記憶體組檔再寫出，不碰目前開啟的文件；目標檔已存在就停止。
工作檔資料夾由環境變數 LOOPFLOW_QTY_WORKFILES_ROOT 推得。
"""
import json, os
import Rhino, System
G = Rhino.Geometry
root = os.environ.get('LOOPFLOW_QTY_WORKFILES_ROOT') or System.Environment.GetEnvironmentVariable('LOOPFLOW_QTY_WORKFILES_ROOT', System.EnvironmentVariableTarget.User)
WD = os.path.join(os.path.dirname(root.rstrip('\\/')), 'WIP_QTY_AI')
SRC, DST = os.path.join(WD, 'QTY_AI_Modeling.3dm'), os.path.join(WD, 'QTY_AI_Claude.3dm')
OFFSET = {'A': 0, 'B': 3000, 'C': 6000}
COLOR = {'Shell': (60,60,60), 'Window': (60,140,200), 'Floor': (170,130,70), 'Wall': (20,20,20), 'Casework': (150,95,40),
         'Furniture': (60,100,160), 'Stair': (120,120,120), 'People': (220,110,70), 'Space': (190,40,40)}

def main():
    if os.path.exists(DST): print('STOP 目標檔已存在', DST); return
    f = Rhino.FileIO.File3dm.Read(SRC)
    if f.Settings.ModelUnitSystem != Rhino.UnitSystem.Centimeters or abs(f.Settings.ModelAbsoluteTolerance-0.1) > 1e-9 or f.Objects.Count:
        print('STOP 範本不符'); return
    ids = {}
    def layer(path):
        if path in ids: return ids[path]
        parent, _, name = path.rpartition('::')
        l = Rhino.DocObjects.Layer(); l.Name = name; l.Id = System.Guid.NewGuid()
        if parent: layer(parent); l.ParentLayerId = f.AllLayers.FindIndex(ids[parent]).Id
        c = COLOR.get(name, (90,90,90)); l.Color = System.Drawing.Color.FromArgb(*c)
        f.AllLayers.Add(l)
        ids[path] = max(q.Index for q in f.AllLayers)
        return ids[path]
    def at(path, name):
        a = Rhino.DocObjects.ObjectAttributes(); a.LayerIndex = layer(path); a.Name = name; return a
    def rect(r, z, path, name, ox):
        p = [G.Point3d(ox+u, v, z) for u, v in ((r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3]),(r[0],r[1]))]
        f.Objects.AddCurve(G.PolylineCurve(p), at(path, name))
    data = json.load(open(os.path.join(SCRIPT_DIR, 'claude_plan.json'), encoding='utf-8'))
    for s in data:
        k, ox = s['key'], OFFSET[s['key']]; P = k + '::PLAN::'
        n = lambda t: '%s_%s' % (k, t)
        rect((-25,-25,1425,825), 0, P+'Shell', n('外牆外緣'), ox); rect((0,0,1400,800), 0, P+'Shell', n('外牆內緣'), ox)
        for i, u in enumerate((60,280,500,720,940,1160)): rect((u,-25,u+180,0), 0, P+'Window', n('大窗_%d' % (i+1)), ox)
        for b in ((680,0,720,800),(1030,0,1070,800)): rect(b, 500, P+'Shell', n('舊樑'), ox)
        for fl in s['floors']: rect(fl['rect'], fl['z'], P+'Floor', n(fl['name']), ox)
        for m in s['marks']:
            r, z = m['rect'], m['z']
            rect(r, z, P+('Shell' if m['kind']=='door' else 'Stair'), n(m['name']), ox)
            if m['kind']=='stair' and m['lv']=='G':
                horiz = r[2]-r[0] > r[3]-r[1]; a, b = (r[0],r[2]) if horiz else (r[1],r[3]); st = (b-a)/15.0
                for i in range(1,15):
                    t = a+i*st
                    q = ((t,r[1]),(t,r[3])) if horiz else ((r[0],t),(r[2],t))
                    f.Objects.AddCurve(G.LineCurve(G.Point3d(ox+q[0][0],q[0][1],0), G.Point3d(ox+q[1][0],q[1][1],0)), at(P+'Stair', n('踏階線')))
        mezz = any(q['lv']=='M' for q in s['floors'])
        for i in s['items']:
            up = i['lv']=='M'
            if up and (not mezz or i['kind'].startswith('column')): continue
            r = i['rect']; z = i['z'] if i['name']!='TV_1' else 0
            lay = {'wall':'Wall','casework':'Casework','shower':'Casework','proxy':'Furniture','person':'People'}.get(i['kind'],'Shell')
            if i['kind']=='column_round':
                f.Objects.AddCurve(G.ArcCurve(G.Circle(G.Point3d(ox+1050,470,0),30)), at(P+lay, n(i['name'])))
            else:
                rect(r, z, P+lay, n(i['name']), ox)
                if i['kind'] in ('proxy','person'):   # 短線指出正面方向（圖塊 rot=0 朝 -V）
                    d = {0:(0,-1),90:(1,0),180:(0,1),270:(-1,0)}[i['rot']]; c = ((r[0]+r[2])/2,(r[1]+r[3])/2)
                    e = ((r[2]-r[0])/2*d[0], (r[3]-r[1])/2*d[1])
                    f.Objects.AddCurve(G.LineCurve(G.Point3d(ox+c[0],c[1],z), G.Point3d(ox+c[0]+e[0],c[1]+e[1],z)), at(P+lay, n(i['name']+'_正面')))
        for q in s['spaces']:
            r = q['rect']; rect(r, q['z'], k+'::REF::Space', n(q['name']), ox)
            f.Objects.AddTextDot(G.TextDot(q['name']+(' +%d' % q['z'] if q['z'] else ''), G.Point3d(ox+(r[0]+r[2])/2,(r[1]+r[3])/2,q['z'])), at(k+'::REF::Text', n(q['name'])))
        f.Objects.AddTextDot(G.TextDot('%s　%s' % (k, s['title']), G.Point3d(ox+700,950,0)), at(k+'::REF::Text', n('標題')))
    print('write', f.Write(DST, 9)); f.Dispose()
    g = Rhino.FileIO.File3dm.Read(DST)
    from collections import Counter
    L = {l.Index: l.FullPath for l in g.AllLayers}
    print('讀回', g.Settings.ModelUnitSystem, g.Settings.ModelAbsoluteTolerance, '物件', g.Objects.Count, '無效', sum(not o.Geometry.IsValid for o in g.Objects))
    for q, c in sorted(Counter(L.get(o.Attributes.LayerIndex) for o in g.Objects).items(), key=str): print(q, c)
    g.Dispose()
main()
