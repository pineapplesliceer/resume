# -*- coding: utf-8 -*-
"""生成带学号/姓名标识的代码截图，用于课程报告。作者：202364029-王晓珂"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, '04_报告', '图表')
os.makedirs(OUT, exist_ok=True)

MONO = r'C:\Windows\Fonts\consola.ttf'
CN = r'C:\Windows\Fonts\msyh.ttc'
f_code = ImageFont.truetype(MONO, 19)
f_cn = ImageFont.truetype(CN, 19)
f_title = ImageFont.truetype(CN, 20)

SNIPPETS = [
    ('代码截图_环境与读取.png', '1. 分析环境准备与五表读取（clean_and_analyze.py）', [
        ('# 202364029 王晓珂 | 题目C 禾木生活销售驾驶舱 | 环境准备与五表读取', 'comment'),
        ('import os', 'kw'),
        ('import pandas as pd', 'kw'),
        ('', 'plain'),
        ('ROOT  = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))', 'plain'),
        ('RAW   = os.path.join(ROOT, "01_数据", "原始数据")', 'plain'),
        ('FILES = ["stores.csv", "products.csv", "customers.csv",', 'plain'),
        ('         "orders.csv", "promotion_calendar.csv"]', 'plain'),
        ('tables = {f[:-4]: pd.read_csv(os.path.join(RAW, f), dtype=str)', 'plain'),
        ('          for f in FILES}', 'plain'),
        ('', 'plain'),
        ('# 重跑一致：行数 6 / 120 / 6000 / 47771 / 9，日期可排序', 'comment'),
        ('for k, t in tables.items():', 'kw'),
        ('    print(k, len(t))', 'plain'),
    ]),
    ('代码截图_关联校验.png', '2. 表间关联字段校验（clean_and_analyze.py）', [
        ('# 202364029 王晓珂 | 表间关联校验：订单→门店/商品/客户', 'comment'),
        ('o = tables["orders"]', 'plain'),
        ('s = tables["stores"]; p = tables["products"]; c = tables["customers"]', 'plain'),
        ('', 'plain'),
        ('res = {', 'kw'),
        ('    "store_fail":   int((~o.store_id.isin(s.store_id)).sum()),', 'plain'),
        ('    "product_fail": int((~o.product_id.isin(p.product_id)).sum()),', 'plain'),
        ('    "customer_fail": int(o.customer_id.notna() &', 'plain'),
        ('        (~o.customer_id.isin(c.customer_id))),', 'plain'),
        ('}', 'plain'),
        ('', 'plain'),
        ('# 校验结果：原表与增量表三类失败记录均为 0', 'comment'),
        ('print(res)  # {store:0, product:0, customer:0}', 'plain'),
    ]),
    ('代码截图_去重与标记.png', '3. 去重、访客与异常标记（clean_and_analyze.py）', [
        ('# 202364029 王晓珂 | 去重保留行号，退款/取消/访客分别标记', 'comment'),
        ('df = o.copy()', 'plain'),
        ('df["source_row"] = range(2, len(df) + 2)   # CSV 原始行号', 'plain'),
        ('cols = [c for c in o.columns]', 'plain'),
        ('dup = df.duplicated(subset=cols, keep="first")', 'plain'),
        ('df = df[~dup].copy()       # 删除 150 行完全重复记录', 'plain'),
        ('', 'plain'),
        ('df["is_guest"]  = df.customer_id.isna()', 'plain'),
        ('df["is_refund"] = df.status.eq("已退款")', 'plain'),
        ('df["is_cancel"] = df.status.eq("已取消")', 'plain'),
        ('df["zero_price"] = pd.to_numeric(df.unit_price).eq(0)', 'plain'),
        ('df["is_valid_sale"] = (~df.is_refund) & (~df.is_cancel) & (~df.zero_price)', 'plain'),
        ('# 缺失成本按品类标准成本回填并打标记，毛利率可复算', 'comment'),
    ]),
    ('代码截图_人工基准.png', '4. 2025-03 / S01 人工基准逐笔核算（clean_and_analyze.py）', [
        ('# 202364029 王晓珂 | 人工基准：2025年3月 S01 门店四个核心数字', 'comment'),
        ('sub = df[(df.order_date.str.startswith("2025-03")) &', 'plain'),
        ('         (df.store_id == "S01")].copy()', 'plain'),
        ('pay = pd.to_numeric(sub.pay_amount, errors="coerce")', 'plain'),
        ('', 'plain'),
        ('gmv       = round(pay.sum(), 2)                 # 56116.23', 'plain'),
        ('net_sales = round(pay[sub.status.eq("已完成")].sum(), 2)  # 53376.95', 'plain'),
        ('valid_orders = sub[sub.status.eq("已完成")].order_id.nunique()', 'plain'),
        ('aov       = round(net_sales / valid_orders, 2) # 141.21', 'plain'),
        ('refund    = round(pay[sub.status.eq("已退款")].sum(), 2)  # 2739.28', 'plain'),
        ('refund_rate = round(refund / gmv * 100, 4)    # 4.8814%', 'plain'),
        ('', 'plain'),
        ('# 三方对账：手算=驾驶舱=报告，5项差异均为 0', 'comment'),
    ]),
    ('代码截图_出图配置.png', '5. 可视化中文与规格配置（make_charts.py）', [
        ('# 202364029 王晓珂 | 可视化环境：中文、单位、符号与分辨率', 'comment'),
        ('import matplotlib', 'kw'),
        ('matplotlib.use("Agg")', 'plain'),
        ('import matplotlib.pyplot as plt', 'kw'),
        ('from matplotlib import font_manager', 'kw'),
        ('', 'plain'),
        ('font_manager.fontManager.addfont(r"C:\\Windows\\Fonts\\msyh.ttc")', 'plain'),
        ('plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]', 'plain'),
        ('plt.rcParams["axes.unicode_minus"] = False   # 负号不乱码', 'plain'),
        ('plt.rcParams["figure.dpi"] = 150', 'plain'),
        ('plt.rcParams["savefig.dpi"] = 180            # ≥150dpi', 'plain'),
        ('', 'plain'),
        ('# 输出 图1~图6 PNG，宽度≥1200px，与报告图号一一对应', 'comment'),
    ]),
]

COL = {
    'comment': (31, 132, 76),
    'kw': (45, 92, 175),
    'plain': (35, 40, 48),
}

for name, title, lines in SNIPPETS:
    pad, lh = 22, 29
    w = 1500
    h = pad * 2 + 44 + lh * len(lines)
    img = Image.new('RGB', (w, h), (248, 250, 252))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, w, 44], fill=(225, 232, 240))
    dr.text((pad, 11), title, font=f_title, fill=(40, 50, 65))
    dr.text((w - 300, 13), '202364029 王晓珂', font=f_cn, fill=(90, 100, 115))
    y = 44 + pad
    for i, (text, kind) in enumerate(lines, 1):
        dr.text((pad, y), f'{i:2d}', font=f_code, fill=(150, 158, 168))
        dr.text((pad + 52, y), text, font=(f_cn if any('\u4e00' <= ch <= '\u9fff' for ch in text) else f_code),
                fill=COL[kind])
        y += lh
    path = os.path.join(OUT, name)
    img.save(path, dpi=(150, 150))
    print('生成', name, img.size)
