import json,copy,os
v=json.load(open('/tmp/claude-0/s/331386400827/scratchpad/up2/n.json'))
v13=json.load(open('seg_v13/Customer_Segmentation_Dashboard_v13.json'))
s=v['state'];W=s['widgets'];S=s['steps']
s['gridLayouts'][0]['pages']=[p for p in s['gridLayouts'][0]['pages'] if p['name'].startswith('page_')]
for k in [k for k,w in W.items() if w['type']=='image' and k.startswith('image_')]: W.pop(k)
pages=s['gridLayouts'][0]['pages'];s['gridLayouts'][0]['numColumns']=24
BLUE='#2F6FE4'
# ---- svgs
def svg(name,color,glyph):
    t=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64"><circle cx="32" cy="32" r="30" fill="{color}" fill-opacity="0.14"/><g fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">{glyph}</g></svg>\n'
    open(f'seg_v17/svg/{name}.svg','w').write(t)
G={
'img_logo':(BLUE,'<rect x="16" y="22" width="32" height="22" rx="4"/><path d="M34 26l-6 8h8l-6 8"/><path d="M22 48h20"/>'),
'img_kpi_accounts':(BLUE,'<path d="M18 46V22l14-6 14 6v24"/><path d="M14 46h36"/><path d="M26 28h4M34 28h4M26 36h4M34 36h4"/>'),
'img_kpi_revenue':('#1FA971','<circle cx="32" cy="32" r="14"/><path d="M26 25h12M26 30h12M28 25c8 0 8 9 0 9l8 8"/>'),
'img_kpi_gensets':('#1BA9C9','<rect x="14" y="24" width="36" height="20" rx="3"/><path d="M33 28l-5 7h7l-5 7"/><path d="M18 48v-4M46 48v-4"/>'),
'img_kpi_per_genset':('#2D9CDB','<path d="M16 46h32"/><path d="M20 46V36M30 46V28M40 46V20"/><path d="M18 24h8M18 20h8M20 20c6 0 6 5 0 5l5 5" stroke-width="2.5"/>'),
'img_kpi_camc_cover':('#8B5CF6','<path d="M32 14l14 5v11c0 9-6 15-14 19-8-4-14-10-14-19V19z"/><path d="M26 32l5 5 8-9"/>'),
'img_kpi_potential':('#E8A317','<circle cx="32" cy="32" r="16"/><circle cx="32" cy="32" r="9"/><circle cx="32" cy="32" r="2.5"/><path d="M32 12v6M32 46v6M12 32h6M46 32h6"/>'),
'img_ins_biggest_segment':(BLUE,'<circle cx="32" cy="32" r="16"/><path d="M32 32V16M32 32l13 9"/>'),
'img_ins_fastest_growing':('#1FA971','<path d="M14 44l12-12 8 8 16-18"/><path d="M40 22h10v10"/>'),
'img_ins_biggest_risk':('#E5484D','<path d="M32 15l18 31H14z"/><path d="M32 28v8M32 41v1"/>'),
'img_ins_biggest_opening':('#E8A317','<path d="M25 40c-5-3-7-8-5-13s8-8 14-6 9 8 6 14c-1 2-3 3-4 5H29c-1-2-3-3-4-5z"/><path d="M28 48h8M30 52h4"/>'),
}
for k,(c,g) in G.items(): svg(k,c,g)
def img(name):
    return {"parameters":{"alignmentX":"center","alignmentY":"center","altText":name,"fit":"fitheight","image":{"name":name+"svg","namespace":""},"interactions":[]},"type":"image"}
def st(bg,bc,edges,r,w): return {"backgroundColor":bg,"borderColor":bc,"borderEdges":edges,"borderRadius":r,"borderWidth":w}
# ---- bar step
def bar(expr):
    parts=[f"when {expr} >= {i/10-0.05:.2f} then \"{'▰'*i}{'▱'*(10-i)}\"" for i in range(10,0,-1)]
    return "case "+" ".join(parts)+f" else \"{'▱'*10}\" end"
q=S['kpi']['query'].rstrip()
bars={'B_Acc':'1','B_Rev':"('Revenue_Cr' / 'Potential_Cr')",'B_Gen':"('Measured_Gensets' / 'Gensets')",'B_Per':"('Dated_Gensets' / 'Gensets')",
 'B_Camc':"('Contract_Cover_Pct' / 100)",'B_Pot':"(1 - ('Revenue_Cr' / 'Potential_Cr'))",'B_Duty':"('Duty_Hrs_Month' / 720)",'B_12y':"('Past_12y_Pct_of_Dated' / 100)"}
cols=['Accounts','Revenue_Cr','Gensets','Rs_L_per_Genset','Contract_Cover_Pct','Duty_Hrs_Month','Past_12y_Pct_of_Dated','Potential_Cr','Dated_Gensets','Measured_Gensets']
q2=q+"\nq = foreach q generate "+", ".join(f"'{c}' as '{c}'" for c in cols)+", "+", ".join(f"{bar(e)} as '{k}'" for k,e in bars.items())+";"
S['kbar']={**S['kpi'],'label':'kbar','query':q2}
S['kbar'].pop('broadcastFacet',None); S['kbar']['broadcastFacet']=False
# ---- kpi cards
cap={'kpi_Accounts':('B_Acc','Accounts in view','#2F6FE4'),'kpi_Revenue_Cr':('B_Rev','of benchmark potential','#1FA971'),
 'kpi_Gensets':('B_Gen','with duty-hour data','#1BA9C9'),'kpi_Rs_L_per_Genset':('B_Per','with install date','#2D9CDB'),
 'kpi_Contract_Cover_Pct':('B_Camc','of revenue under CAMC','#8B5CF6'),'kpi_Potential_Cr':('B_Pot','gap still open','#E8A317'),
 'kpi_Duty_Hrs_Month':('B_Duty','of 720 hrs a month','#1BA9C9'),'kpi_Past_12y_Pct_of_Dated':('B_12y','past 12 years old','#E5484D')}
icons={'kpi_Accounts':'img_kpi_accounts','kpi_Revenue_Cr':'img_kpi_revenue','kpi_Gensets':'img_kpi_gensets','kpi_Rs_L_per_Genset':'img_kpi_per_genset','kpi_Contract_Cover_Pct':'img_kpi_camc_cover','kpi_Potential_Cr':'img_kpi_potential'}
def bartext(f,c,capt):
    return {"parameters":{"content":{"richTextContent":[{"attributes":{"size":"13px","color":c,"bold":True},"insert":"[B]"},{"attributes":{"align":"left"},"insert":"\n"},
      {"attributes":{"size":"10px","color":"#5B6B80"},"insert":capt},{"attributes":{"align":"left"},"insert":"\n"}],
      "values":{"B":{"compact":False,"field":f,"sourceType":"result","step":"kbar"}}},"interactions":[],"showActionMenu":False},"type":"text"}
# nav tiles
short=['1  Overview','2  Who','3  Fleet','4  Grid','5  Priority','6  Triggers','7  Parts','8  Trend','9  Data']
full=[ '1  Overview','2  Who they are','3  Fleet profile','4  Targeting grid','5  Priority accounts','6  Triggers','7  Parts & pitches','8  Trend','9  Data coverage']
def navtile(i,j):
    sel=i==j
    return {"parameters":{"content":{"richTextContent":[{"attributes":{"color":"#FFFFFF" if sel else "#33475B","size":"14px" if sel else "11px","bold":sel,"align":"center"},"insert":(full if sel else short)[j]},{"attributes":{"align":"left"},"insert":"\n"}]},
      "interactions":[] if sel else [{"actions":[{"destinationLink":{"name":f"page_{j+1}"},"destinationType":"page","type":"navigate"}],"event":"click"}],"showActionMenu":False},"type":"text"}
W.pop('navigation_1',None)
for p in pages:
    i=int(p['name'].split('_')[1])-1
    old=p['widgets']; new_first=[]; new=[]
    shift = (i==0)
    for w in old:
        n=w['name']
        if n=='navigation_1': continue
        w['column']*=2; w['colspan']*=2
        if n.startswith('title_'):
            w['colspan']-=2
        if w['row']>=4: w['row']-=1
        new.append(w)
    # title logo
    W['img_logo']=img('img_logo')
    new.append({"colspan":2,"column":22,"name":"img_logo","row":0,"rowspan":2,"widgetStyle":st('#F3F6FB','#F3F6FB',["all"],0,1)})
    # nav
    col=0
    for j in range(9):
        sel=j==i; span=7 if sel else (3 if j==8 or (i==8 and j==7) else 2)
        nm=f"nav_{i}_{j}"; W[nm]=navtile(i,j)
        new.append({"colspan":span,"column":col,"name":nm,"row":2,"rowspan":1,"widgetStyle":st(BLUE if sel else '#FFFFFF',BLUE if sel else '#E3E8F0',["all"],20,1)})
        col+=span
    # kpis
    cards=[];extra=[]
    for w in list(new):
        n=w['name']
        if n in cap:
            f,c,colr=cap[n]
            r=w['row'];cc=w['column'];sp=w['colspan']
            new.remove(w)
            cn='card_'+n[4:]; W[cn]={"parameters":{"alignmentX":"left","alignmentY":"top","fit":"original","interactions":[]},"type":"container"}
            cards.append({"colspan":sp,"column":cc,"name":cn,"row":r,"rowspan":3,"widgetStyle":st('#FFFFFF',colr,["top"],12,4)})
            ic=icons.get(n); off=0
            if ic:
                W[ic]=img(ic); W[ic]['parameters']['alignmentX']='left'; extra.append({"colspan":1,"column":cc,"name":ic,"row":r,"rowspan":1,"widgetStyle":st('#FFFFFF','#FFFFFF',[],0,0)}); off=1
            ln='lbl_'+n[4:]; ttl=W[n]['parameters'].get('title','')
            W[ln]={"parameters":{"content":{"richTextContent":[{"attributes":{"size":"11px","color":"#33475B","bold":True},"insert":ttl.upper()},{"attributes":{"align":"left"},"insert":"\n"}]},"interactions":[],"showActionMenu":False},"type":"text"}
            extra.append({"colspan":sp-off,"column":cc+off,"name":ln,"row":r,"rowspan":1,"widgetStyle":st('#FFFFFF','#FFFFFF',[],0,0)})
            W[n]['parameters']['title']=''
            extra.append({"colspan":sp,"column":cc,"name":n,"row":r+1,"rowspan":1,"widgetStyle":st('#FFFFFF','#FFFFFF',[],0,0)})
            bn='bar_'+n[4:]; W[bn]=bartext(f,colr,c)
            extra.append({"colspan":sp,"column":cc,"name":bn,"row":r+2,"rowspan":1,"widgetStyle":st('#FFFFFF','#FFFFFF',[],0,0)})
    # insights icons
    insmap={'ins_1':'img_ins_biggest_segment','ins_2':'img_ins_fastest_growing','ins_3':'img_ins_biggest_risk','ins_4':'img_ins_biggest_opening'}
    for w in list(new):
        if w['name'] in insmap:
            ic=insmap[w['name']];W[ic]=img(ic);W[ic]['parameters']['alignmentX']='left';W[ic]['parameters']['alignmentY']='top'
            k=int(w['name'][-1]); w['row']=9+2*(k-1); w['rowspan']=2
            bg=w['widgetStyle']['backgroundColor']
            extra.append({"colspan":1,"column":w['column'],"name":ic,"row":w['row'],"rowspan":1,"widgetStyle":st(bg,bg,[],8,0)})
            w['column']+=1;w['colspan']-=1
    p['widgets']=cards+new+extra
# tighten: charts rows on page 1 shrink
p0=pages[0]['widgets']
for w in p0:
    if w['name'] in('ch_lob','ch_month'): w['rowspan']=8
    if w['name'] in('repeater_1','ch_act_p1'): w['row']=17; w['rowspan']=10
rp=W['repeater_1']['parameters']
for k,h in rp['headerCellProperties'].items():
    h['widgetStyle'] if False else None
    h['parameters']['content']['richTextContent'][0]['attributes'].update({'size':'10px','color':'#5B6B80'})
    for r_ in h['parameters']['content']['richTextContent']:
        if 'align' in r_['attributes'] and r_['attributes']['align']=='center': r_['attributes']['align']='right'
    h.setdefault('widgetStyle',{})
for k,c in rp['cellProperties'].items():
    if c['type']=='number': c['parameters']['textAlignment']='right'; c['parameters']['numberSize']=13; c['parameters']['numberBold']=False
    if c['type']=='text':
        for r_ in c['parameters']['content']['richTextContent']:
            if r_['attributes'].get('bold'): r_['attributes']['size']='12px'; r_['attributes']['bold']=False; r_['attributes']['color']='#091A3E'
            if r_['attributes'].get('align')=='center': r_['attributes']['align']='right'
v['label']=v.get('label','')
json.dump(v,open('seg_v17/Customer_Segmentation_Dashboard_v17.json','w'),ensure_ascii=False)
# validate
for p in pages:
    names=[w['name'] for w in p['widgets']]
    for w in p['widgets']:
        assert w['name'] in W,w['name']
        assert w['column']+w['colspan']<=24,(p['name'],w)
        wd=W[w['name']]; st_=wd['parameters'].get('step')
        if st_: assert st_ in S,(w['name'],st_)
print('ok',len(W),len(S))
for w in p0: print(w['name'],w['row'],w['column'],w['colspan'],w['rowspan'])
