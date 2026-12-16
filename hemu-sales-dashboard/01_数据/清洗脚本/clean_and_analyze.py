# -*- coding: utf-8 -*-
"""
禾木生活销售经营分析驾驶舱 —— 数据清洗与分析主脚本
作者：202364029-王晓珂（23级大数据·商务大数据分析方向）
随机种子：20261015（教师发放）；脚本内不依赖随机数，重跑结果完全一致。
运行：python clean_and_analyze.py
说明：所有路径均相对于脚本所在交付包目录，无硬编码绝对路径。
"""
import json, os, csv
from collections import defaultdict
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
# 优先使用包内自包含的原始数据；若不存在则回退到同级 assignment_source
RAW_LOCAL = os.path.join(ROOT, '01_数据', '原始数据')
INC_LOCAL = os.path.join(ROOT, '01_数据', '增量数据')
if os.path.isdir(RAW_LOCAL) and os.path.isdir(INC_LOCAL):
    RAW, INC = RAW_LOCAL, INC_LOCAL
else:
    BASE = os.path.join(os.path.dirname(ROOT), 'assignment_source',
                        '期末大作业交付包_23级大数据（商务大数据分析方向）班',
                        '23级大数据（商务大数据分析方向）班')
    RAW = os.path.join(BASE, '01_题目素材包', '题目C_中小零售企业销售经营分析驾驶舱', '90_原始数据')
    INC = os.path.join(BASE, '02_教师分阶段发放', '题目C_第三步增量数据')
OUT = ROOT

CLEAN_DIR = os.path.join(OUT, '01_数据', '清洗后数据')
MID_DIR = os.path.join(OUT, '02_分析', '中间结果')
APP_DIR = os.path.join(OUT, '03_应用')
for d in (CLEAN_DIR, MID_DIR, APP_DIR):
    os.makedirs(d, exist_ok=True)


def read_csv(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[''])


def num(s):
    return pd.to_numeric(s, errors='coerce')


def to_month(s):
    return s.str.slice(0, 7)


# ---------------------------------------------------------------- 读取
stores = read_csv(os.path.join(RAW, 'stores.csv'))
products = read_csv(os.path.join(RAW, 'products.csv'))
customers = read_csv(os.path.join(RAW, 'customers.csv'))
orders = read_csv(os.path.join(RAW, 'orders.csv'))
promo = read_csv(os.path.join(RAW, 'promotion_calendar.csv'))
ext = read_csv(os.path.join(INC, 'orders_ext.csv'))

report = {}
report['row_counts'] = {
    'stores': len(stores), 'products': len(products), 'customers': len(customers),
    'orders': len(orders), 'promotion_calendar': len(promo), 'orders_ext': len(ext),
}
print('原始行数:', report['row_counts'])

# ---------------------------------------------------------------- 关联校验
def check_link(o, name):
    res = {
        'store_fail': int((~o.store_id.isin(stores.store_id)).sum()),
        'product_fail': int((~o.product_id.isin(products.product_id)).sum()),
        'customer_fail': int((o.customer_id.notna() & (~o.customer_id.isin(customers.customer_id))).sum()),
    }
    res['name'] = name
    return res

link_v1 = check_link(orders, 'orders.csv')
link_v2 = check_link(pd.concat([orders, ext], ignore_index=True), 'orders+orders_ext')
report['link_check'] = [link_v1, link_v2]
print('关联校验:', report['link_check'])

# ---------------------------------------------------------------- 清洗规则
def clean(df, stage):
    """stage: 'v1' 初始 / 'v2' 全量(含增量)"""
    df = df.copy()
    df['source_row'] = range(2, len(df) + 2)          # CSV 物理行号，便于回溯
    df['dataset'] = stage
    # 规则1：整行完全相同视为重复记录，保留首次出现行，记录被删行号
    cols = [c for c in df.columns if c != 'source_row']
    dup_mask = df.duplicated(subset=cols, keep='first')
    removed_rows = df.loc[dup_mask, 'source_row'].tolist()
    df = df.loc[~dup_mask].copy()
    # 规则2：访客订单标记
    df['is_guest'] = df.customer_id.isna()
    # 规则3：状态标记（互斥）
    df['is_refund'] = df.status.eq('已退款')
    df['is_cancel'] = df.status.eq('已取消')
    df['is_done'] = df.status.eq('已完成')
    # 规则4：异常标记
    df['unit_price_n'] = num(df.unit_price)
    df['pay_amount_n'] = num(df.pay_amount)
    df['cost_amount_n'] = num(df.cost_amount)
    df['discount_n'] = num(df.discount_amount)
    df['qty_n'] = num(df.quantity)
    df['rating_n'] = num(df.rating)
    df['is_zero_price'] = df.unit_price_n.eq(0)
    df['is_cost_missing'] = df.cost_amount_n.isna()
    # 成本缺失用商品标准成本回填（可复算），并单列标记
    cost_map = dict(zip(products.product_id, num(products.cost_price)))
    df['cost_filled'] = df.cost_amount_n.fillna(df.product_id.map(cost_map))
    # 规则5：有效销售 = 已完成（退款、取消均不进入净销售额）
    df['is_valid_sale'] = df.is_done & (~df.is_zero_price)
    df['month'] = to_month(df.order_date)
    # 退款归属：v1 退款行按其 order_date 所在月冲减；v2 回溯到代理“原下单月”
    # 代理规则（数据无原订单日期字段，已写入口径卡与局限说明）：
    #   同一 customer_id 的最近一笔更早“已完成”订单月份；找不到则保留退款月，并标记不可回溯。
    df['refund_month_v1'] = df.month
    df['refund_month_v2'] = df.month
    df['refund_untraceable'] = False
    if 'is_refund' in df:
        done = df[df.is_done][['customer_id', 'order_date', 'month']].copy()
        done['odt'] = pd.to_datetime(done.order_date, errors='coerce')
        by_cust = {k: g.sort_values('odt') for k, g in done.groupby('customer_id', dropna=False)}
        for idx, row in df[df.is_refund].iterrows():
            cid = row.customer_id
            if pd.isna(cid) or cid not in by_cust:
                df.at[idx, 'refund_untraceable'] = True
                continue
            g = by_cust[cid]
            odt = pd.to_datetime(row.order_date, errors='coerce')
            earlier = g[g.odt < odt]
            if len(earlier):
                df.at[idx, 'refund_month_v2'] = earlier.iloc[-1]['month']
            else:
                df.at[idx, 'refund_untraceable'] = True
    return df, removed_rows

clean_v1, removed_v1 = clean(orders, 'v1')
clean_v2, removed_v2 = clean(pd.concat([orders, ext], ignore_index=True), 'v2')
report['dedup'] = {
    'v1_removed_rows': removed_v1,
    'v1_removed_count': len(removed_v1),
    'v2_removed_count': len(removed_v2),
    'v1_rows_after': len(clean_v1), 'v2_rows_after': len(clean_v2),
}
print('去重:', report['dedup']['v1_removed_count'], '→', len(clean_v1), '行')

# ---------------------------------------------------------------- 数据质量
def quality(df):
    return {
        'rows': len(df),
        'orders': int(df.order_id.nunique()),
        'guest_rows': int(df.is_guest.sum()),
        'guest_order_rate': round(df[df.order_id.notna()].groupby('order_id').is_guest.first().mean(), 4),
        'refund_rows': int(df.is_refund.sum()),
        'cancel_rows': int(df.is_cancel.sum()),
        'zero_price_rows': int(df.is_zero_price.sum()),
        'cost_missing_rows': int(df.is_cost_missing.sum()),
        'rating_missing_rate': round(df.rating.isna().mean(), 4),
        'refund_untraceable': int(df.refund_untraceable.sum()),
    }
report['quality'] = {'v1': quality(clean_v1), 'v2': quality(clean_v2)}
print('质量:', report['quality'])

# 保存清洗后数据（保留可回溯行号）
keys = ['source_row', 'dataset', 'order_id', 'order_date', 'month', 'store_id', 'channel',
        'customer_id', 'product_id', 'quantity', 'unit_price', 'discount_amount', 'pay_amount',
        'cost_amount', 'cost_filled', 'status', 'coupon_code', 'rating',
        'is_guest', 'is_refund', 'is_cancel', 'is_done', 'is_zero_price', 'is_cost_missing',
        'is_valid_sale', 'refund_month_v1', 'refund_month_v2', 'refund_untraceable']
clean_v1[keys].to_csv(os.path.join(CLEAN_DIR, 'orders_clean_v1.csv'), index=False, encoding='utf-8-sig')
clean_v2[keys].to_csv(os.path.join(CLEAN_DIR, 'orders_clean_v2.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 人工基准（2025-03 / S01）
def baseline(df):
    s = df[(df.month == '2025-03') & (df.store_id == 'S01')].copy()
    gmv_rows = s[(~s.is_cancel)]                       # GMV：含退款、不含取消
    net_rows = s[s.is_valid_sale]                      # 净销售额：已完成且单价非0
    refund_rows = s[s.is_refund]
    cancel_rows = s[s.is_cancel]
    gmv = round(gmv_rows.pay_amount_n.sum(), 2)
    net = round(net_rows.pay_amount_n.sum(), 2)
    valid_orders = net_rows.order_id.nunique()
    aov = round(net / valid_orders, 2) if valid_orders else 0
    refund_amt = round(refund_rows.pay_amount_n.sum(), 2)
    refund_rate = round(refund_amt / gmv * 100, 4) if gmv else 0
    return {
        'rows_total': len(s), 'rows_after_dedup': len(s),
        'gmv': gmv, 'net_sales': net, 'valid_orders': int(valid_orders),
        'aov': aov, 'refund_amount': refund_amt, 'refund_rate_pct': refund_rate,
        'refund_orders': int(refund_rows.order_id.nunique()),
        'cancel_orders': int(cancel_rows.order_id.nunique()),
        'guest_orders': int(s[s.is_guest].order_id.nunique()),
        'customer_count': int(net_rows.customer_id.nunique()),
        'detail_rows': int(len(net_rows)),
    }
base_v1 = baseline(clean_v1)
report['baseline'] = base_v1
print('人工基准 2025-03 S01:', base_v1)

# 逐笔明细（含公式列，供手算稿核对）
s = clean_v1[(clean_v1.month == '2025-03') & (clean_v1.store_id == 'S01')].copy()
detail_cols = ['source_row', 'order_id', 'order_date', 'channel', 'customer_id', 'product_id',
               'quantity', 'unit_price', 'discount_amount', 'pay_amount', 'cost_amount',
               'status', 'is_guest', 'is_refund', 'is_cancel', 'is_zero_price', 'is_valid_sale']
s[detail_cols].to_csv(os.path.join(MID_DIR, '手算基准_2025-03_S01_逐笔.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 指标口径卡
cards = [
    dict(id='M01', name='GMV（成交总额）', definition='去重后已支付订单（含退款、不含取消）的实付金额合计',
         formula='Σ pay_amount，status∈{已完成,已退款}', numerator='Σ pay_amount',
         denominator='—', scope='全量/可切片', source='orders.csv', version='v1',
         note='退款在发生月按正额计入GMV，净销售额中扣减；取消订单不计入'),
    dict(id='M02', name='净销售额', definition='去重后已完成且单价非0订单的实付金额合计',
         formula='Σ pay_amount，status=已完成 且 unit_price>0', numerator='Σ pay_amount',
         denominator='—', scope='全量/可切片', source='orders.csv', version='v1',
         note='退款、取消、0元异常单均不进入；v2退款回溯调整见口径卡M08'),
    dict(id='M03', name='客单价', definition='净销售额 / 有效订单数（按order_id去重）',
         formula='净销售额 ÷ COUNT(DISTINCT order_id where 有效销售)', numerator='净销售额',
         denominator='有效订单数', scope='全量/可切片', source='orders.csv', version='v1',
         note='以订单为单位而非客户；多行订单只算1单'),
    dict(id='M04', name='退款率（金额口径）', definition='退款实付金额 / GMV',
         formula='Σ pay_amount(已退款) ÷ GMV ×100%', numerator='退款金额',
         denominator='GMV', scope='全量/可切片', source='orders.csv', version='v1',
         note='另有订单口径退款率=退款订单数/总订单数，二者不可混用'),
    dict(id='M05', name='访客订单占比', definition='customer_id为空的订单数 / 总订单数',
         formula='COUNT(DISTINCT order_id where customer_id空) ÷ 总订单数', numerator='访客订单数',
         denominator='总订单数', scope='全量/可切片', source='orders.csv', version='v1',
         note='访客不计入客户数与复购率分子分母，但计入GMV/净销售额'),
    dict(id='M06', name='取消订单处理', definition='取消订单不计入GMV与净销售额，单列统计',
         formula='剔除 status=已取消 的行', numerator='—', denominator='—',
         scope='全量/可切片', source='orders.csv', version='v1',
         note='备选方案：计入GMV再冲减。影响GMV约2%，净销售额不变；选择剔除以保持口径简洁'),
    dict(id='M07', name='门店归属（含改名/闭店）', definition='以store_id为唯一键，门店改名/闭店不改写历史归属',
         formula='按 store_id 关联 stores.csv', numerator='—', denominator='—',
         scope='全量', source='orders.csv + stores.csv', version='v1',
         note='S06自2027-01闭店，历史订单保留；如门店改名，新旧名称映射到同一store_id'),
    dict(id='M08', name='跨月退款归属（v2变更）', definition='v1退款计入退款发生月；v2回溯至原订单下单月',
         formula='v1: 退款额记入 order_date 月；v2: 记入 refund_month_v2',
         numerator='退款金额', denominator='月份/门店', scope='v2全量', source='orders.csv+orders_ext.csv',
         version='v2', note='数据无原订单日期字段：以同客户最近一笔更早已完成订单月份作可复算代理；无法回溯者单列'),
]
with open(os.path.join(OUT, '02_分析', '指标口径卡.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(cards[0].keys())); w.writeheader(); w.writerows(cards)

# ---------------------------------------------------------------- 聚合立方（供驾驶舱四类筛选联动）
cat_map = dict(zip(products.product_id, products.category))
def build_cube(df, refund_col):
    d = df.copy()
    d['category'] = d.product_id.map(cat_map)
    # 净销售额口径：v2按退款回溯调整——先把退款额从退款月减去、加到原下单月
    rows = []
    # 销售聚合（已完成）
    sale = d[d.is_valid_sale]
    g = sale.groupby(['month', 'store_id', 'channel', 'category'], dropna=False).agg(
        net=('pay_amount_n', 'sum'), orders=('order_id', 'nunique'),
        qty=('qty_n', 'sum'), cost=('cost_filled', 'sum'),
        customers=('customer_id', 'nunique'), rating=('rating_n', 'mean'))
    g = g.reset_index()
    # GMV（含退款，不含取消）
    gmv = d[~d.is_cancel].groupby(['month', 'store_id', 'channel', 'category'], dropna=False).agg(
        gmv=('pay_amount_n', 'sum')).reset_index()
    # 退款额按归属月聚合
    ref = d[d.is_refund].copy()
    ref['alloc_month'] = ref[refund_col]
    refg = ref.groupby(['alloc_month', 'store_id', 'channel', 'category'], dropna=False).agg(
        refund=('pay_amount_n', 'sum'), ref_orders=('order_id', 'nunique')).reset_index()
    refg = refg.rename(columns={'alloc_month': 'month'})
    # 合并
    base = pd.concat([g[['month','store_id','channel','category']], gmv[['month','store_id','channel','category']],
                      refg[['month','store_id','channel','category']]]).drop_duplicates()
    base = base.merge(g, on=['month','store_id','channel','category'], how='left')
    base = base.merge(gmv, on=['month','store_id','channel','category'], how='left')
    base = base.merge(refg, on=['month','store_id','channel','category'], how='left')
    base = base.fillna(0)
    return base

cube_v1 = build_cube(clean_v1, 'refund_month_v1')
cube_v2 = build_cube(clean_v2, 'refund_month_v2')
cube_v1.to_csv(os.path.join(MID_DIR, '聚合立方_v1.csv'), index=False, encoding='utf-8-sig')
cube_v2.to_csv(os.path.join(MID_DIR, '聚合立方_v2.csv'), index=False, encoding='utf-8-sig')
print('立方维度:', cube_v1.shape, cube_v2.shape)

# ---------------------------------------------------------------- 驾驶舱数据(JSON)
def cube_records(cube):
    return [[r.month, r.store_id, r.channel, r.category,
             round(r.net,2), int(r.orders), round(r.gmv,2), round(r.refund,2),
             round(r.qty or 0,2), round(r.cost or 0,2), int(r.customers or 0),
             round(float(r.rating or 0),3)] for r in cube.itertuples()]

store_names = dict(zip(stores.store_id, stores.store_name))
detail_v1 = clean_v1[clean_v1.is_valid_sale][['month','store_id','channel','product_id',
                    'order_id','customer_id','pay_amount_n','cost_filled','qty_n','status']].copy()
detail_v1['category'] = detail_v1.product_id.map(cat_map)
detail_records = [[r.month, r.store_id, r.channel, r.category, r.order_id,
                   '' if pd.isna(r.customer_id) else r.customer_id,
                   round(r.pay_amount_n,2), round(r.cost_filled,2), int(r.qty_n)]
                  for r in detail_v1.itertuples()]

app_data = {
    'meta': {'student': '202364029-王晓珂', 'title': '禾木生活销售经营分析驾驶舱',
             'seed': '20261015', 'v1_range': '2024-12 ~ 2026-11', 'v2_range': '2024-12 ~ 2027-02'},
    'store_names': store_names,
    'categories': sorted(set(cat_map.values())),
    'channels_v1': sorted(clean_v1.channel.dropna().unique().tolist()),
    'channels_v2': sorted(clean_v2.channel.dropna().unique().tolist()),
    'cube_v1': cube_records(cube_v1),
    'cube_v2': cube_records(cube_v2),
    'detail': detail_records,
    'baseline': base_v1,
    'quality': report['quality'],
}
with open(os.path.join(APP_DIR, 'dashboard_data.json'), 'w', encoding='utf-8') as f:
    json.dump(app_data, f, ensure_ascii=False, separators=(',', ':'))
print('驾驶舱数据大小:', os.path.getsize(os.path.join(APP_DIR, 'dashboard_data.json')) // 1024, 'KB')

with open(os.path.join(MID_DIR, 'analysis_report.json'), 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print('完成核心清洗与分析。')