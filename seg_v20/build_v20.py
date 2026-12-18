import json,copy,math
d=json.load(open('../seg_v19/Customer_Segmentation_Dashboard_v19.json'))
s=d['state'];g=s['gridLayouts'][0];W=s['widgets']
def S(bg,bc,ed,r,w):
    return {"backgroundColor":bg,"borderColor":bc,"borderEdges":ed,"borderRadius":r,"borderWidth":w}
def it(n,r,c,cs,rs,st): return {"name":n,"row":r,"column":c,"colspan":cs,"rowspan":rs,"widgetStyle":st}
WH="#FFFFFF";BD="#E3E8F0";NO=S(WH,WH,[],0,1);NO0=S(WH,WH,[],0,0)
# ---------- navigation (from v17 file): labels, sizes, radius 20 ----------
short=["Overview","Who","Fleet","Grid","Priority","Triggers","Parts","Trend","Data"]
full=["Overview","Who they are","Fleet profile","Targeting grid","Priority accounts","Triggers","Parts & pitches","Trend","Data coverage"]
def nav(p,row):
    ws=[];col=1
    for i in range(9):
        sel=(i==p)
        lab=("%d  %s"%(i+1,full[i] if sel else short[i]))
        n=len(lab)
        cs=math.ceil((n*8.4+26)/38) if sel else max(2,math.ceil((n*6.3+22)/38))
        nm="nav_%d_%d"%(p,i)
        st=S("#2F6FE4","#2F6FE4",["all"],20,1) if sel else S(WH,BD,["all"],20,1)
        ws.append(it(nm,row,col,cs,3,st));col+=cs
        at={"color":"#FFFFFF","size":"14px","bold":True,"align":"center"} if sel else {"color":"#33475B","size":"11px","bold":False,"align":"center"}
        inter=[] if sel else [{"actions":[{"destinationLink":{"name":"page_%d"%(i+1)},"destinationType":"page","type":"navigate"}],"event":"click"}]
        W[nm]={"parameters":{"content":{"richTextContent":[{"attributes":at,"insert":lab},{"attributes":{"align":"left"},"insert":"\n"}]},"interactions":inter,"showActionMenu":False},"type":"text"}
    assert col<=28,col
    return ws
# ---------- page 1: user's edited layout ----------
cards=[("Accounts","2F6FE4",16,1),("Revenue_Cr","1FA971",16,9),("Gensets","1BA9C9",8,17),("Rs_L_per_Genset","2D9CDB",16,25),("Contract_Cover_Pct","8B5CF6",16,33),("Potential_Cr","E8A317",16,41)]
imgn={"Accounts":"img_kpi_accounts","Revenue_Cr":"img_kpi_revenue","Gensets":"img_kpi_gensets","Rs_L_per_Genset":"img_kpi_per_genset","Contract_Cover_Pct":"img_kpi_camc_cover","Potential_Cr":"img_kpi_potential"}
L=[]
for k,c,r,col in cards: L.append(it("card_"+k,13,col,8,12,S(WH,"#"+c,["top"],r,4)))
L.append(it("ins_panel",25,33,16,30,S(WH,BD,["all"],12,1)))
L.append(it("img_logo",0,0,3,9,NO))
TS={"borderRadius":0,"backgroundColor":WH,"borderColor":BD,"borderEdges":[],"borderWidth":1}
L.append(it("title_0",0,3,25,9,TS))
FS=S(WH,BD,["all"],8,1)
L.append(it("filters_0",0,28,21,10,FS))
L+=nav(0,9)
L.append(it("note_camc",10,28,21,3,S("#EAF2FF","#C9DCF9",["all"],8,1)))
L.append(it("ch_month",25,1,16,30,{"borderEdges":[]}))
L.append(it("ch_lob",25,17,16,30,{"borderEdges":[]}))
L.append(it("tbl_title",55,1,29,6,S(WH,BD,["top","left","right"],0,1)))
L.append(it("repeater_1",61,1,29,24,S(WH,BD,["bottom","left","right"],0,1)))
L.append(it("ch_act_p1",55,30,19,30,{"borderEdges":[]}))
for k,c,r,col in cards:
    L.append(it(imgn[k],13,col,2,4,NO));L.append(it("lbl_"+k,13,col+2,6,4,NO))
    L.append(it("kpi_"+k,17,col,8,4,NO0));L.append(it("bar_"+k,21,col,8,4,NO0))
L.append(it("ins_title",26,34,14,5,NO0))
for n,(im,bg,bc) in enumerate([("img_ins_biggest_segment","#EAF2FF","#2F6FE4"),("img_ins_fastest_growing","#E8F8F0","#1FA971"),("img_ins_biggest_risk","#FDECEC","#E5484D"),("img_ins_biggest_opening","#FFF6E0","#E8A317")]):
    r=31+6*n
    L.append(it(im,r,34,1,6,S(bg,bc,["left"],8,3)));L.append(it("ins_%d"%(n+1),r,35,13,6,S(bg,bg,[],8,1)))
L.append(it("container_2",0,0,28,9,S(WH,BD,["all"],0,1)))
pages=g['pages'];pages[0]['widgets']=L
for k in W:
    if k=="img_logo" or k.startswith("img_kpi_"):
        W[k]['parameters']['alignmentX']="center";W[k]['parameters']['alignmentY']="center"
W["container_2"]={"type":"container","parameters":{"fit":"original","alignmentX":"left","alignmentY":"top"}}
# ---------- pages 2-9: same header, content shifted up 2 rows ----------
for pi in range(1,9):
    pg=pages[pi];new=[]
    old=pg['widgets']
    for w in old:
        n=w['name']
        if n=="img_logo" or n.startswith("title_") or n.startswith("filters_") or n.startswith("nav_"): continue
        w['row']-=2
        ws=w['widgetStyle']
        if ws.get('borderEdges')==['top'] and ws.get('borderWidth') in (4,5):
            ws['borderRadius']=16;ws['borderWidth']=4
        new.append(w)
    fn="filters_%d"%pi
    if fn not in W: W[fn]=copy.deepcopy(W["filters_0"])
    hdr=[it("img_logo",0,0,3,9,NO),it("title_%d"%pi,0,3,25,9,TS),it(fn,0,28,21,10,FS)]+nav(pi,9)+[]
    pg['widgets']=hdr+new+[it("container_2",0,0,28,9,S(WH,BD,["all"],0,1))]
json.dump(d,open('Customer_Segmentation_Dashboard_v20.json','w'),indent=2,ensure_ascii=False)
# validate
bad=0
for p in pages:
    occ={}
    for w in p['widgets']:
        if w['name'] not in W: print('missing',w['name']);bad+=1
        assert w['column']+w['colspan']<=50,w['name']
    print(p['name'],max(w['row']+w['rowspan'] for w in p['widgets']),[ (w['colspan']) for w in p['widgets'] if w['name'].startswith('nav')])
print('bad',bad)
