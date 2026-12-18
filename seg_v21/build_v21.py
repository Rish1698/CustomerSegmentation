import json,copy
S='/tmp/claude-0/s/331386400827/scratchpad/pasted.json'
d=json.load(open(S))
st=d['state']; W=st['widgets']; pages=st['gridLayouts'][0]['pages']
# --- kbar: numeric 0-100 fields for the gauges
q=st['steps']['kbar']['query']
add=("round(100 * 'Revenue_Cr' / 'Potential_Cr', 1) as 'P_Rev', round(100 * 'Measured_Gensets' / 'Gensets', 1) as 'P_Gen', "
     "round(100 * 'Dated_Gensets' / 'Gensets', 1) as 'P_Per', round('Contract_Cover_Pct', 1) as 'P_Camc', "
     "round(100 * (1 - 'Revenue_Cr' / 'Potential_Cr'), 1) as 'P_Pot', round(100 * 'Duty_Hrs_Month' / 720, 1) as 'P_Duty', "
     "round('Past_12y_Pct_of_Dated', 1) as 'P_12y', ")
k="case when 1 >= 0.95"
assert q.count(k)==1
st['steps']['kbar']['query']=q.replace(k,add+k)
base=W['chart_2']
def gauge(field,color,mx=100):
    w=copy.deepcopy(base); p=w['parameters']
    p['columnMap']['plots']=[field]; p['max']=mx
    p['colors']={x:color for x in ('lowColor1','lowColor2','mediumColor1','mediumColor2','highColor1','highColor2')}
    return w
W['chart_2']['parameters']['colors']={x:'#2F6FE4' for x in W['chart_2']['parameters']['colors']}
cards=[ # page idx, bar widget, new chart name, field, color
 (0,'bar_Revenue_Cr','chart_rev','P_Rev','#1FA971'),
 (0,'bar_Gensets','chart_gen','P_Gen','#1BA9C9'),
 (0,'bar_Rs_L_per_Genset','chart_per','P_Per','#2D9CDB'),
 (0,'bar_Contract_Cover_Pct','chart_camc','P_Camc','#8B5CF6'),
 (0,'bar_Potential_Cr','chart_pot','P_Pot','#E8A317'),
 (2,'bar_Duty_Hrs_Month','chart_duty','P_Duty','#1BA9C9'),
 (2,'bar_Past_12y_Pct_of_Dated','chart_12y','P_12y','#E5484D')]
border=pages[0]['widgets'][-1]['widgetStyle']  # chart_2 style
assert pages[0]['widgets'][-1]['name']=='chart_2'
for pi,bar,cn,f,col in cards:
    W[cn]=gauge(f,col)
    c=W[bar]['parameters']['content']
    c['richTextContent']=c['richTextContent'][:2]; c.pop('values',None)
    for it in pages[pi]['widgets']:
        if it['name']==bar:
            it['rowspan']=2
            pages[pi]['widgets'].append(dict(row=23,column=it['column'],rowspan=2,colspan=it['colspan'],name=cn,widgetStyle=copy.deepcopy(border)))
            break
# --- pages 2-9: header + nav like page 1
labels=[p['label'] for p in pages]
for pi in range(1,9):
    for it in pages[pi]['widgets']:
        n=it['name']
        if n.startswith('filters_'): it['rowspan']=9
    navs=[it for it in pages[pi]['widgets'] if it['name'].startswith('nav_')]
    col=1
    for i,it in enumerate(sorted(navs,key=lambda x:int(x['name'].split('_')[2]))):
        sel=(i==pi); it['column']=col; it['colspan']=8 if sel else 4; it['row']=9; it['rowspan']=3
        it['widgetStyle']['borderRadius']=16; col+=it['colspan']+1
json.dump(d,open('Customer_Segmentation_Dashboard_v21.json','w'),indent=2,ensure_ascii=False)
bad=[it['name'] for p in pages for it in p['widgets'] if it['name'] not in W]
print('bad',bad,'maxcol',max(it['column']+it['colspan'] for p in pages for it in p['widgets']))
