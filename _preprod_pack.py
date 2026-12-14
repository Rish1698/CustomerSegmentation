"""Build the CRM Analytics implementation pack for the CumminsPrepod sandbox (14 Dec 2026).

Writes to Desktop/cumminsprepod/segmentation_crma/:
  load/   Account_Seg_Tags.csv, Account_Seg_Master.csv          (Data Loader -> Account fields)
  csv/    SEG_Segment_Taxonomy, SEG_Item_Class, SEG_Model_HP, SEG_Engine_Platform (CSV datasets)
  control/SEG_Account_expected.csv, control_totals.json           (reconciliation targets)
All Ids are cumminsprod Ids; the preprod session must check they exist in the sandbox.
"""
import os, re, json, shutil, pandas as pd, numpy as np

OUT = r'C:/Users/VinayJunghare/OneDrive - DealerMatix Technologies Pvt Ltd/Desktop/cumminsprepod/segmentation_crma'
for s in ['load', 'csv', 'control', 'reference']:
    os.makedirs(f'{OUT}/{s}', exist_ok=True)

d = pd.read_pickle('_lob.pkl')                       # 4,187 cohort, index = master account id

# ---- 1. research tags -> Account fields --------------------------------------------------------
t = pd.read_excel('Cummins_Rank1_4187_Segment_Tagging.xlsx', sheet_name='Tagging', dtype={'Account Id': str})
reason = (t['One Line Reasoning'].fillna('') + np.where(t['Website Referred'].notna(), ' | Source: ' + t['Website Referred'].astype(str), ''))
tags = pd.DataFrame({
    'Id': t['Account Id'],
    'Seg_Researched_Segment__c': t['Segment Tagged'],
    'Seg_Confidence__c': t['Confidence'],
    'Seg_Reasoning__c': reason.str.slice(0, 32000),
    'Seg_Channel_Override__c': t['Account Id'].map(d.verified_channel.fillna(False).astype(bool)).fillna(False).map({True: 'true', False: 'false'}),
    'Seg_Tagged_On__c': '2026-09-20',
})
assert len(tags) == 4187 and tags.Id.is_unique
tags.to_csv(f'{OUT}/load/Account_Seg_Tags.csv', index=False, encoding='utf-8')

# ---- 2. dedup master -> Seg_Master_Account__c ---------------------------------------------------
u = pd.read_pickle('_u2.pkl')
m = u.loc[u.acct_id != u.entity_b, ['acct_id', 'entity_b']].rename(columns={'acct_id': 'Id', 'entity_b': 'Seg_Master_Account__c'})
m.to_csv(f'{OUT}/load/Account_Seg_Master.csv', index=False)

# ---- 3. segment taxonomy ------------------------------------------------------------------------
segs = sorted(set(t['Segment Tagged'].dropna()))
def group(s):
    if s.startswith('Channel'): return 'Channel'
    if s.startswith('Unclear'): return 'Unclear'
    g = re.split(r'\s*-\s*', s, maxsplit=1)[0].strip()
    return g
def lob(s):
    if 'Metro and Rail' in s: return 'Railways'
    if s == 'Mining': return 'Mining'
    if s.startswith('Marine'): return 'Marine'
    if s.startswith('Channel'): return 'Non Powergen'
    if s.startswith('Unclear'): return 'Not classified'
    return 'Powergen'
pd.DataFrame({'Segment': segs, 'Segment_Group': [group(s) for s in segs], 'Default_LOB': [lob(s) for s in segs]}) \
  .to_csv(f'{OUT}/csv/SEG_Segment_Taxonomy.csv', index=False)

# ---- 4. item classes ----------------------------------------------------------------------------
it = pd.read_pickle('_items_cls.pkl')
D = it.desc.astype(str).str.upper()
DEF = D.str.contains(r'\bDEF\b|DIESEL EXHAUST FLUID \(|ADBLUE', regex=True) & ~D.str.contains('FILTER|HEADER|LINE,|TANK|SENSOR|PUMP|HOSE')
RETRO = D.str.contains(r'RETROFIT EMISSION|\bRECD\b|RETROFIT AIR POLLUTION|^DUAL FUEL KIT,? ?\d|^DUAL FUEL KIT \d', regex=True)
PCC = D.str.contains(r'\bPCC\b|POWER ?COMMAND', regex=True) & D.str.contains('KIT|CONVERSION|CONTROL', regex=True)
ic = pd.DataFrame({'Item_Code': it.index, 'Description': it.desc, 'Item_Class': it.cls, 'Family': it.family,
                   'Campaignable': np.where(it.cls.eq('Part'), 'Yes', 'No'),
                   'Trigger_Type': np.select([DEF, RETRO, PCC], ['DEF', 'Retrofit', 'PCC'], '')})
ic.to_csv(f'{OUT}/csv/SEG_Item_Class.csv', index=False, encoding='utf-8')

# ---- 5. engine model -> HP class (same rule as _fill_apply.py) ----------------------------------
AM = {'AccountId': 'acct_id', 'HPType__c': 'hptype', 'AssetEngineModel__c': 'model'}
a = pd.read_csv('Asset-5_8_2026.csv', dtype=str, low_memory=False, usecols=list(AM)).rename(columns=AM)
a = a[a.acct_id.notna()]
hp0 = a.hptype.replace({'QLHP': 'LHP', 'QMHP': 'MHP', 'QHHP': 'HHP'})
hp0 = hp0.where(hp0.isin(['LHP', 'MHP', 'HHP']))
a = a.assign(model_n=a.model.str.upper().str.strip(), h=hp0)
kn = a[a.h.notna() & a.model_n.notna()]
cnt = kn.groupby(['model_n', 'h']).size().rename('n').reset_index().sort_values(['model_n', 'n'], ascending=[True, False])
cnt['tot'] = cnt.groupby('model_n').n.transform('sum'); cnt['share'] = cnt.n / cnt.tot
top = cnt.drop_duplicates('model_n'); top = top[top.share >= 0.8]
fs = json.load(open('_fill_stats.json'))
assert len(top) == fs['model_map_models'], (len(top), fs['model_map_models'])
top.rename(columns={'model_n': 'Engine_Model_Upper', 'h': 'HP_Class', 'n': 'Gensets_In_Class', 'tot': 'Gensets_Classed', 'share': 'Share'}) \
   .round({'Share': 3}).to_csv(f'{OUT}/csv/SEG_Model_HP.csv', index=False)

# ---- 6. engine platform rules (for a CASE formula) ----------------------------------------------
src = open('_acct_attr.py', encoding='utf-8').read()
plat = re.findall(r"\('([^']+)',\s*r'([^']+)'\)", src.split('PLAT = [')[1].split(']\n')[0] + ']')
pd.DataFrame([(i + 1, n, p) for i, (n, p) in enumerate(plat)], columns=['Order', 'Platform', 'Regex_on_EngineSeries_then_Model']) \
  .to_csv(f'{OUT}/csv/SEG_Engine_Platform.csv', index=False)

# ---- 7. control: expected SEG_Account rows and totals --------------------------------------------
acc = pd.read_excel(os.environ.get('DD','Cummins_Segmentation_Dashboard_Data.xlsx'), sheet_name='Accounts')
acc.to_csv(f'{OUT}/control/SEG_Account_expected.csv', index=False, encoding='utf-8')
stp = json.load(open('_stp.json'))
ctl = {
  'window': 'invoices 1 Jan 2025 - 3 Aug 2026 (19 months); assets as of 5 Aug 2026',
  'base_accounts_invoicing_masters': 105314,
  'cohort_555_accounts': int(len(d)), 'cohort_revenue_cr': round(float(d.revenue.sum()) / 1e7, 1),
  'powergen_accounts': int(((d.LOB == 'Powergen') & ~d.is_channel.astype(bool)).sum()) if 'is_channel' in d else None,
  'lob_counts': d.LOB.value_counts().to_dict(),
  'criticality_counts': d.criticality.value_counts().to_dict(),
  'hp_class_counts': d.hp_class_acct.value_counts().to_dict() if 'hp_class_acct' in d else None,
  'dedup_duplicates_remapped': int(len(m)), 'tagged_accounts': int(len(tags)),
  'model_hp_models': int(len(top)), 'item_classes': int(len(ic)),
  'priority_verdicts': 'PRIORITY = Manufacturing - Auto, Manufacturing - Process',
}
json.dump(ctl, open(f'{OUT}/control/control_totals.json', 'w'), indent=1, default=str)
print(json.dumps(ctl, indent=1, default=str))
print('tags', len(tags), 'master map', len(m), 'taxonomy', len(segs), 'items', len(ic),
      'DEF/RETRO/PCC', int(DEF.sum()), int(RETRO.sum()), int(PCC.sum()), 'models', len(top), 'platforms', len(plat))
