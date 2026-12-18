import json,math
SRC='/tmp/claude-0/s/331386400827/scratchpad/up2/n.json'
v=json.load(open(SRC));s=v['state'];W=s['widgets'];S=s['steps']
G0=s['gridLayouts'][0];G0['numColumns']=50;G0['rowHeight']='fine'
G0['pages']=[p for p in G0['pages'] if p['name'].startswith('page_')]
for k in [k for k,w in W.items() if w['type']=='image' and k.startswith('image_')]: W.pop(k)
BLUE='#2F6FE4'
def st(bg,bc,edges,r,w): return {"backgroundColor":bg,"borderColor":bc,"borderEdges":edges,"borderRadius":r,"borderWidth":w}
NO=st('#FFFFFF','#FFFFFF',[],0,0)
# ---------- SVGs: cell = 1 col (38px) wide; KPI cell 4 fine rows (47px), insight cell 6 rows (70px), logo 2 cols x 5 rows ----------
GL={
'img_kpi_accounts':(BLUE,'<circle cx="24" cy="22" r="8"/><path d="M8 50c0-9 7-14 16-14s16 5 16 14"/><circle cx="46" cy="26" r="6"/>'),
'img_kpi_revenue':('#1FA971','<circle cx="32" cy="32" r="22"/><path d="M22 22h20M22 30h20M26 22c14 0 14 15 0 15l14 14"/>'),
'img_kpi_gensets':('#1BA9C9','<rect x="6" y="16" width="52" height="30" rx="5"/><path d="M34 21l-9 12h11l-9 12"/><path d="M14 52v-6M50 52v-6"/>'),
'img_kpi_per_genset':('#2D9CDB','<path d="M8 54h48"/><path d="M14 54V38M28 54V26M42 54V14"/>'),
'img_kpi_camc_cover':('#8B5CF6','<path d="M32 6l22 8v16c0 14-9 22-22 28-13-6-22-14-22-28V14z"/><path d="M22 32l8 8 13-15"/>'),
'img_kpi_potential':('#E8A317','<circle cx="32" cy="32" r="24"/><circle cx="32" cy="32" r="13"/><circle cx="32" cy="32" r="3"/>'),
'img_ins_biggest_segment':(BLUE,'<circle cx="32" cy="32" r="24"/><path d="M32 8v24l17 12"/>'),
'img_ins_fastest_growing':('#1FA971','<path d="M6 48l18-18 12 12 22-24"/><path d="M42 18h16v16"/>'),
'img_ins_biggest_risk':('#E5484D','<path d="M32 6l28 50H4z"/><path d="M32 24v16M32 47v2"/>'),
'img_ins_biggest_opening':('#E8A317','<path d="M20 40c-8-5-10-14-6-21s14-11 22-8 13 11 9 20c-2 4-5 6-6 9H26c-1-3-4-5-6-9z"/><path d="M26 52h12M28 58h8"/>'),
}
def icon_svg(vw,vh,x,y,size,color,glyph):
    sc=size/64
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}">'
      f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="6" fill="{color}" fill-opacity="0.14"/>'
      f'<g transform="translate({x+size*0.2:.2f},{y+size*0.2:.2f}) scale({sc*0.6:.4f})" fill="none" stroke="{color}" stroke-width="{1.6/(sc*0.6):.1f}" stroke-linecap="round" stroke-linejoin="round">{glyph}</g></svg>\n')
for k,(c,g) in GL.items():
    t_=icon_svg(40,47,13,11,25,c,g) if k.startswith('img_kpi') else icon_svg(40,70,10,11,26,c,g)
    pass
(lambda s:None)('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 76 59" width="76" height="59"><g transform="translate(2,5) scale(0.76)"><path d="M34 2L8 36h20L18 62 52 24H32z" fill="#2F6FE4"/><path d="M50 18L34 40h14L40 60 62 34H50z" fill="#1FA971"/></g></svg>\n')
SUF='svg1'
def img(name,y='center'):
    return {"parameters":{"alignmentX":"left","alignmentY":"top","altText":name,"fit":"original","image":{"name":name+SUF,"namespace":""},"interactions":[]},"type":"image"}
# ---------- kbar step (rounded, display-ready) ----------
def bar(expr):
    parts=[f"when {expr} >= {i/10-0.05:.2f} then \"{'▰'*i}{'▱'*(10-i)}\"" for i in range(10,0,-1)]
    return "case "+" ".join(parts)+f" else \"{'▱'*10}\" end"
q=S['kpi']['query'].rstrip()
bars={'B_Acc':'1','B_Rev':"('Revenue_Cr' / 'Potential_Cr')",'B_Gen':"('Measured_Gensets' / 'Gensets')",'B_Per':"('Dated_Gensets' / 'Gensets')",
 'B_Camc':"('Contract_Cover_Pct' / 100)",'B_Pot':"(1 - ('Revenue_Cr' / 'Potential_Cr'))",'B_Duty':"('Duty_Hrs_Month' / 720)",'B_12y':"('Past_12y_Pct_of_Dated' / 100)"}
rnd={'Revenue_Cr':1,'Rs_L_per_Genset':2,'Contract_Cover_Pct':1,'Duty_Hrs_Month':0,'Past_12y_Pct_of_Dated':1,'Potential_Cr':1}
cols=['Accounts','Revenue_Cr','Gensets','Rs_L_per_Genset','Contract_Cover_Pct','Duty_Hrs_Month','Past_12y_Pct_of_Dated','Potential_Cr']
sel=[f"round('{c}', {rnd[c]}) as '{c}'" if c in rnd else f"'{c}' as '{c}'" for c in cols]
S['kbar']={**S['kpi'],'label':'kbar','broadcastFacet':False,
 'query':q+"\nq = foreach q generate "+", ".join(sel)+", "+", ".join(f"{bar(e)} as '{k}'" for k,e in bars.items())+";"}
# ---------- KPI definitions ----------
K={'kpi_Accounts':('B_Acc','Accounts in the current filter','#2F6FE4','{Accounts}','Accounts'),
 'kpi_Revenue_Cr':('B_Rev','of benchmark potential','#1FA971','\u20b9{Revenue_Cr} Cr','Revenue_Cr'),
 'kpi_Gensets':('B_Gen','with duty-hour data','#1BA9C9','{Gensets}','Gensets'),
 'kpi_Rs_L_per_Genset':('B_Per','Revenue \u00f7 gensets \u00b7 with install date','#2D9CDB','\u20b9{Rs_L_per_Genset} L','Rs_L_per_Genset'),
 'kpi_Contract_Cover_Pct':('B_Camc','CAMC invoice value \u00f7 all invoice value','#8B5CF6','{Contract_Cover_Pct}%','Contract_Cover_Pct'),
 'kpi_Potential_Cr':('B_Pot','Peer benchmark (not a forecast) \u00b7 gap open','#E8A317','\u20b9{Potential_Cr} Cr','Potential_Cr'),
 'kpi_Duty_Hrs_Month':('B_Duty','of 720 hrs a month','#1BA9C9','{Duty_Hrs_Month} h','Duty_Hrs_Month'),
 'kpi_Past_12y_Pct_of_Dated':('B_12y','of dated gensets past 12 years','#E5484D','{Past_12y_Pct_of_Dated}%','Past_12y_Pct_of_Dated')}
ICON={'kpi_Accounts':'img_kpi_accounts','kpi_Revenue_Cr':'img_kpi_revenue','kpi_Gensets':'img_kpi_gensets','kpi_Rs_L_per_Genset':'img_kpi_per_genset','kpi_Contract_Cover_Pct':'img_kpi_camc_cover','kpi_Potential_Cr':'img_kpi_potential'}
def bind(field): return {"compact":False,"field":field,"sourceType":"result","step":"kbar"}
def valtext(fmt,field,size,color,bold):
    runs=[];vals={}
    import re
    for part in re.split(r'(\{[A-Za-z_0-9]+\})',fmt):
        if not part: continue
        if part.startswith('{'): f=part[1:-1];vals[f]=bind(f);runs.append({"attributes":{"size":size,"color":color,"bold":bold},"insert":'['+f+']'})
        else: runs.append({"attributes":{"size":size,"color":color,"bold":bold},"insert":part})
    runs.append({"attributes":{"align":"left"},"insert":"\n"})
    return {"parameters":{"content":{"richTextContent":runs,"values":vals},"interactions":[],"showActionMenu":False},"type":"text"}
def kpi_cap(f,color,cap):
    return {"parameters":{"content":{"richTextContent":[{"attributes":{"size":"11px","color":"#5B6B80"},"insert":cap},{"attributes":{"align":"left"},"insert":"\n"},{"attributes":{"size":"12px","color":color,"bold":True},"insert":"[B]"},{"attributes":{"align":"left"},"insert":"\n"}],"values":{"B":bind(f)}},"interactions":[],"showActionMenu":False},"type":"text"}

# ---------- nav / layout (50 col x fine rows; col ~38px, row ~11.75px at 1905 wide) ----------
LABEL=['Overview','Who they are','Fleet profile','Targeting grid','Priority accounts','Triggers','Parts & pitches','Trend','Data coverage']
WID=[max(2,math.ceil((len(l)*6.2+20)/38)) for l in LABEL]
NAVW=sum(WID)
def navtile(i,j):
    on=i==j
    return {"parameters":{"content":{"richTextContent":[{"attributes":{"color":"#FFFFFF" if on else "#33475B","size":"13px","bold":on,"align":"center"},"insert":LABEL[j]},{"attributes":{"align":"left"},"insert":"\n"}]},
      "interactions":[] if on else [{"actions":[{"destinationLink":{"name":f"page_{j+1}"},"destinationType":"page","type":"navigate"}],"event":"click"}],"showActionMenu":False},"type":"text"}
W.pop('navigation_1',None)
W['img_logo']=img('img_logo')
def L(name,r,c,cs,rs,style=None): return {"colspan":cs,"column":c,"name":name,"row":r,"rowspan":rs,"widgetStyle":style if style is not None else {}}
def header(i,old,out):
    tname=[w['name'] for w in old if w['name'].startswith('title_')][0]
    fl=[w['name'] for w in old if W.get(w['name'],{}).get('type')=='filterpanel']
    out.append(L('img_logo',1,1,2,8,NO))
    out.append(L(tname,1,4,23,8,{}))
    if fl:
        f=W[fl[0]]['parameters'];f['filterItemOptions']['borderRadius']=6;f['itemsPerRow']=5
        out.append(L(fl[0],0,28,21,10,st('#FFFFFF','#E3E8F0',["all"],8,1)))
    col=1
    for j in range(9):
        nm=f"nav_{i}_{j}";W[nm]=navtile(i,j);on=i==j
        out.append(L(nm,10,col,WID[j],3,st(BLUE if on else '#FFFFFF',BLUE if on else '#E3E8F0',["all"],20,1)));col+=WID[j]
    return tname,(fl[0] if fl else None)
def kpi_card(name,r,c,cs,cards,extra):
    f,cap,colr,fmt,field=K[name]; n=name[4:]
    W['card_'+n]={"parameters":{"alignmentX":"left","alignmentY":"top","fit":"original","interactions":[]},"type":"container"}
    cards.append(L('card_'+n,r,c,cs,12,st('#FFFFFF',colr,["top"],12,5)))
    ic=ICON.get(name);off=0
    if ic: W[ic]=img(ic); extra.append(L(ic,r,c,1,4,NO)); off=1
    ttl=W[name]['parameters'].get('title','') or n.replace('_',' ')
    W['lbl_'+n]=valtext(ttl.upper(),None,"11px","#33475B",True)
    extra.append(L('lbl_'+n,r,c+off,cs-off,4,NO))
    W[name]=valtext(fmt,field,"26px","#1B2A41",True)
    extra.append(L(name,r+4,c,cs,4,NO))
    W['bar_'+n]=kpi_cap(f,colr,cap)
    extra.append(L('bar_'+n,r+8,c,cs,4,NO))
for p in G0['pages']:
    i=int(p['name'].split('_')[1])-1
    old=p['widgets'];ex={w['name']:w for w in old}
    out=[];cards=[];extra=[]
    tname,fname=header(i,old,out)
    if i==0:
        out.append(L('note_camc',10,28,21,3,st('#EAF2FF','#C9DCF9',["all"],8,1)))
        for k,name in enumerate(['kpi_Accounts','kpi_Revenue_Cr','kpi_Gensets','kpi_Rs_L_per_Genset','kpi_Contract_Cover_Pct','kpi_Potential_Cr']):
            kpi_card(name,15,1+8*k,8,cards,extra)
        out.append(L('ch_month',28,1,16,30,{"borderEdges":[]}));out.append(L('ch_lob',28,17,16,30,{"borderEdges":[]}))
        W['ins_panel']={"parameters":{"alignmentX":"left","alignmentY":"top","fit":"original","interactions":[]},"type":"container"}
        cards.append(L('ins_panel',28,33,16,30,st('#FFFFFF','#E3E8F0',["all"],12,1)))
        W['ins_title']={"parameters":{"content":{"richTextContent":[{"attributes":{"size":"15px","color":"#1B2A41","bold":True},"insert":"Executive Insights"},{"attributes":{"align":"left"},"insert":"\n"},{"attributes":{"size":"11px","color":"#5B6B80"},"insert":"Biggest segment, growth, risk and opening"},{"attributes":{"align":"left"},"insert":"\n"}]},"interactions":[],"showActionMenu":False},"type":"text"}
        extra.append(L('ins_title',29,34,14,5,NO))
        imap={'ins_1':'img_ins_biggest_segment','ins_2':'img_ins_fastest_growing','ins_3':'img_ins_biggest_risk','ins_4':'img_ins_biggest_opening'}
        for k,nm in enumerate(['ins_1','ins_2','ins_3','ins_4']):
            sty=ex[nm]['widgetStyle'];bg=sty['backgroundColor'];edge=sty['borderColor']
            ic=imap[nm];W[ic]=img(ic,'top');r=34+6*k
            for run in W[nm]['parameters']['content']['richTextContent']:
                if run['attributes'].get('size')=='15px': run['attributes']['size']='14px'
            extra.append(L(ic,r,34,1,6,st(bg,edge,["left"],8,3)))
            extra.append(L(nm,r,35,13,6,st(bg,bg,[],8,1)))
        W['tbl_title']={"parameters":{"content":{"richTextContent":[{"attributes":{"size":"15px","color":"#1B2A41","bold":True},"insert":"Where the revenue sits: top Powergen sub-segments"},{"attributes":{"align":"left"},"insert":"\n"},{"attributes":{"size":"11px","color":"#5B6B80"},"insert":"Tinted columns show the metric type \u00b7 Sub-segments belong to Powergen only."},{"attributes":{"align":"left"},"insert":"\n"}]},"interactions":[],"showActionMenu":False},"type":"text"}
        out.append(L('tbl_title',59,1,29,6,st('#FFFFFF','#E3E8F0',["top","left","right"],12,1)))
        out.append(L('repeater_1',65,1,29,24,st('#FFFFFF','#E3E8F0',["bottom","left","right"],12,1)))
        out.append(L('ch_act_p1',59,30,19,30,{"borderEdges":[]}))
    else:
        base=min(w['row'] for w in old if not(w['name'] in(tname,fname,'navigation_1') or W.get(w['name'],{}).get('type')=='filterpanel'))
        for w in old:
            n=w['name']
            if n in(tname,fname,'navigation_1') or W.get(n,{}).get('type')=='filterpanel': continue
            if n in K:
                kpi_card(n,15+(w['row']-base)*4,1+w['column']*4,w['colspan']*4,cards,extra);continue
            w['column']=1+w['column']*4;w['colspan']*=4;w['rowspan']*=4
            w['row']=15+(w['row']-base)*4+(1 if w['row']-base>=3 else 0)
            out.append(w)
    p['widgets']=cards+out+extra
# ---------- chart styling (page 1) ----------
m=W['ch_month']['parameters'];m['legend'].update(position='bottom-center');m['showPoints']=False;m['title']['fontSize']=15
m['measureAxis1']['showAxis']=True;m['dimensionAxis']['showTitle']=False;m['measureAxis1']['showTitle']=False;m['measureAxis2']['showTitle']=False
o=W['ch_lob']['parameters'];o['legend'].update(position='right-center');o['centerText']='Rs Cr billed';o['inner']=62;o['title']['fontSize']=15
a=W['ch_act_p1']['parameters'];a['dimensionAxis']['title']='';a['dimensionAxis']['showTitle']=False;a['title']['fontSize']=15
# ---------- repeater ----------
S['segr']['query']=S['segr']['query'].replace('limit q 12','limit q 9')
rp=W['repeater_1']['parameters']
rp['cardProperties']['styles'].update(topPadding=2,bottomPadding=2,leftPadding=4,rightPadding=4,borderColor='#EEF2F7')
C=rp['cellProperties'];H=rp['headerCellProperties']
for k in ('text_51','text_54','text_55'): C.pop(k,None)
pos={'text_40':(0,13),'number_21':(13,7),'number_22':(20,5),'text_52':(25,4),'number_23':(29,3),'text_53':(32,4),'number_24':(36,6),'number_25':(42,8)}
for k,(c,cs) in pos.items():
    C[k]['position'].update(column=c,colspan=cs,row=0,rowspan=2)
    if C[k]['type']=='number':
        C[k]['parameters'].update(textAlignment='right',numberSize=13,numberBold=False)
    else:
        for r_ in C[k]['parameters']['content']['richTextContent']:
            if 'size' in r_['attributes']: r_['attributes']['size']='12px' if k=='text_40' else '9px'
            if k=='text_40': r_['attributes'].update(bold=False,color='#091A3E')
hp={'text_60':(0,13),'text_61':(13,7),'text_62':(20,9),'text_63':(29,7),'text_64':(36,6),'text_65':(42,8)}
for k,(c,cs) in hp.items():
    h=H[k];h['position'].update(column=c,colspan=cs,row=0,rowspan=1)
    h['widgetStyle']=st('#F6F8FB','#E3E8F0',["bottom"],0,1) if 'widgetStyle' in h else None
    if h['widgetStyle'] is None: del h['widgetStyle']
    for r_ in h['parameters']['content']['richTextContent']:
        if 'size' in r_['attributes']: r_['attributes'].update(size='10px',color='#5B6B80')
        if r_['attributes'].get('align')=='center': r_['attributes']['align']='left' if k=='text_60' else 'right'
# ---------- validate ----------
bad=0
for p in G0['pages']:
    for w in p['widgets']:
        if w['name'] not in W: print('MISSING',w['name']);bad+=1
        if w['column']+w['colspan']>50: print('WIDE',p['name'],w['name']);bad+=1
        st_=W[w['name']]['parameters'].get('step')
        if st_ and st_ not in S: print('STEP',w['name']);bad+=1
        for cp in (W[w['name']]['parameters'].get('content') or {}).get('values',{}).values():
            if cp.get('step') not in S: print('VSTEP',w['name']);bad+=1
json.dump(v,open('seg_v19/Customer_Segmentation_Dashboard_v19.json','w'),ensure_ascii=False)
print('bad',bad,'navw',NAVW,WID)
