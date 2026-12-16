# -*- coding: utf-8 -*-
"""生成报告图表（PNG，>=150dpi，宽>=1200px，中文正常）。作者：202364029-王晓珂"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CLEAN = os.path.join(ROOT,'01_数据','清洗后数据')
CHART = os.path.join(ROOT,'04_报告','图表')
os.makedirs(CHART, exist_ok=True)
# 中文字体
font_manager.fontManager.addfont(r'C:\Windows\Fonts\msyh.ttc')
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 180

v1 = pd.read_csv(os.path.join(CLEAN,'orders_clean_v1.csv'))
v2 = pd.read_csv(os.path.join(CLEAN,'orders_clean_v2.csv'))
local_p = os.path.join(ROOT,'01_数据','原始数据','products.csv')
p = pd.read_csv(local_p if os.path.exists(local_p) else os.path.join(os.path.dirname(ROOT),'assignment_source',
    '期末大作业交付包_23级大数据（商务大数据分析方向）班','23级大数据（商务大数据分析方向）班',
    '01_题目素材包','题目C_中小零售企业销售经营分析驾驶舱','90_原始数据','products.csv'))
cat = dict(zip(p.product_id,p.category))
for d in (v1,v2):
    d['category']=d.product_id.map(cat)
    d['pay']=pd.to_numeric(d.pay_amount,errors='coerce')

s1 = v1[v1.is_valid_sale]
COL = ['#2f7fb5','#5b6fd6','#37a58e','#e0a020','#d9534f','#8a6fd6','#2aa6c9','#7a8a9e']

def save(fig, name):
    fig.set_size_inches(9, 4.6)
    fig.tight_layout()
    path = os.path.join(CHART, name)
    fig.savefig(path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    # 规格护栏：宽度≥1200px、保存 dpi≥150（饼图等紧凑布局会被 tight 裁窄）
    from PIL import Image
    im = Image.open(path)
    if im.width < 1200:
        h = round(im.height * 1200 / im.width)
        im = im.resize((1200, h), Image.LANCZOS)
        im.save(path, dpi=(180, 180))
    print('生成', name)

# 图1 月度销售趋势
m = s1.groupby('month')['pay'].sum()/10000
fig, ax = plt.subplots()
xs = range(len(m))
ax.plot(list(xs), m.values, marker='o', color=COL[0], lw=2.2, ms=4, label='净销售额')
ax.set_title('图1 月度净销售额趋势（2024-12—2026-11）', fontsize=14, fontweight='bold')
ax.set_xlabel('月份'); ax.set_ylabel('净销售额（万元）')
ax.set_xticks(list(xs)); ax.set_xticklabels(m.index, rotation=60, ha='right', fontsize=8)
# 高亮 2025 双11 所在位置（用整数索引，避免引入额外分类标签）
if '2025-11' in m.index:
    i = list(m.index).index('2025-11')
    ax.axvspan(i-0.4, i+0.4, color='#e0a020', alpha=.18, label='2025双11')
ax.grid(alpha=.25); ax.legend(loc='upper left', fontsize=9)
save(fig,'图1_月度销售趋势.png')

# 图2 渠道净销售额对比
ch = s1.groupby('channel')['pay'].sum().sort_values()/10000
fig, ax = plt.subplots()
ax.barh(ch.index, ch.values, color=[COL[2],COL[1],COL[0]][:len(ch)])
for i,v in enumerate(ch.values): ax.text(v+2,i,f'{v:.1f}',va='center',fontsize=10)
ax.set_title('图2 渠道净销售额对比（2024-12—2026-11）',fontsize=14,fontweight='bold')
ax.set_xlabel('净销售额（万元）'); ax.set_ylabel('渠道'); ax.grid(axis='x',alpha=.25)
save(fig,'图2_渠道净销售额对比.png')

# 图3 品类结构占比
ca = s1.groupby('category')['pay'].sum().sort_values(ascending=False)/10000
fig, ax = plt.subplots()
wedges, texts, autotexts = ax.pie(ca.values, labels=ca.index, autopct='%1.1f%%',
    colors=COL[:len(ca)], startangle=100, textprops={'fontsize':10},
    wedgeprops={'width':0.55,'edgecolor':'white'})
for t in autotexts: t.set_fontsize(9)
ax.set_title('图3 品类结构占比（按净销售额，全周期）',fontsize=14,fontweight='bold')
save(fig,'图3_品类结构占比.png')

# 图4 门店同比（2025 vs 2026）
s1 = s1.copy(); s1['yr']=s1.month.str[:4]
pv = s1.pivot_table(index='store_id',columns='yr',values='pay',aggfunc='sum').fillna(0)/10000
pv = pv.loc[:,['2025','2026']]
fig, ax = plt.subplots()
x = range(len(pv)); w=0.36
ax.bar([i-w/2 for i in x], pv['2025'], w, label='2025', color=COL[0])
ax.bar([i+w/2 for i in x], pv['2026'], w, label='2026', color=COL[3])
for i,k in enumerate(pv.index):
    g=(pv.loc[k,'2026']/pv.loc[k,'2025']-1)*100
    ax.text(i,max(pv.loc[k])+3,f'{g:+.0f}%',ha='center',fontsize=10,color=COL[4] if g<0 else COL[2])
ax.set_xticks(list(x)); ax.set_xticklabels(pv.index)
ax.set_title('图4 门店净销售额同比（2025 vs 2026）',fontsize=14,fontweight='bold')
ax.set_ylabel('净销售额（万元）'); ax.legend(); ax.grid(axis='y',alpha=.25)
save(fig,'图4_门店同比.png')

# 图5 退款率按渠道
gmv = v1[~v1.is_cancel].groupby('channel')['pay'].sum()
ref = v1[v1.is_refund].groupby('channel')['pay'].sum()
rate = (ref/gmv*100).sort_values()
fig, ax = plt.subplots()
bars=ax.bar(rate.index, rate.values, color=[COL[2],COL[0],COL[4]][:len(rate)])
for b,v in zip(bars,rate.values): ax.text(b.get_x()+b.get_width()/2,v+.15,f'{v:.2f}%',ha='center',fontsize=10)
ax.set_title('图5 各渠道退款率（金额口径 = 退款额/GMV）',fontsize=14,fontweight='bold')
ax.set_ylabel('退款率（%）'); ax.grid(axis='y',alpha=.25)
save(fig,'图5_渠道退款率.png')

# 图6 品类增长 2025 vs 2026
pvc = s1.pivot_table(index='category',columns='yr',values='pay',aggfunc='sum').fillna(0)
pvc['g']=(pvc['2026']/pvc['2025']-1)*100
pvc=pvc.sort_values('g')
fig, ax = plt.subplots()
cols=[COL[4] if v<0 else COL[2] for v in pvc['g']]
ax.barh(pvc.index,pvc['g'],color=cols)
for i,v in enumerate(pvc['g']): ax.text(v+(1 if v>=0 else -1),i,f'{v:+.1f}%',va='center',fontsize=9,
    ha='left' if v>=0 else 'right')
ax.axvline(0,color='#333',lw=.8)
ax.set_title('图6 品类净销售额同比增长率（2026 vs 2025）',fontsize=14,fontweight='bold')
ax.set_xlabel('同比增长率（%）'); ax.grid(axis='x',alpha=.25)
save(fig,'图6_品类增长率.png')

print('全部图表生成完毕')
