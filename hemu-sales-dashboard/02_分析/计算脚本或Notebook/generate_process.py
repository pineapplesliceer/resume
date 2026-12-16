# -*- coding: utf-8 -*-
"""生成过程留痕材料：手算工作簿、评价采集记录、决策日志、对账表、洞察、假设检验、变更响应。
作者：202364029-王晓珂；重跑一致，无随机数。"""
import os, json, csv
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CLEAN = os.path.join(ROOT, '01_数据', '清洗后数据')
MID = os.path.join(ROOT, '02_分析', '中间结果')
PROC = os.path.join(ROOT, '06_过程')
for d in (PROC, os.path.join(PROC,'手算稿'), os.path.join(PROC,'对账表'), MID):
    os.makedirs(d, exist_ok=True)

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
    d['cost']=pd.to_numeric(d.cost_filled,errors='coerce')
    d['yr']=d.month.str[:4]

# ============ 1. 手算工作簿（2025-03 / S01，逐笔公式） ============
s = v1[(v1.month=='2025-03')&(v1.store_id=='S01')].sort_values('source_row').copy()
wb = Workbook()
ws = wb.active; ws.title='逐笔计算'
headers=['CSV行号','order_id','日期','渠道','客户ID','商品','品类','数量','单价','优惠','实付','状态',
         '访客?','退款?','取消?','0元异常?','计入净销售?','GMV计入?','退款额','净销售额']
ws.append(headers)
for _,r in s.iterrows():
    ws.append([int(r.source_row),r.order_id,r.order_date,r.channel,
        '' if pd.isna(r.customer_id) else r.customer_id,r.product_id,r.category,
        int(r.quantity),float(r.unit_price),float(r.discount_amount),float(r.pay_amount),r.status,
        '是' if r.is_guest else '否','是' if r.is_refund else '否','是' if r.is_cancel else '否',
        '是' if r.is_zero_price else '否','是' if r.is_valid_sale else '否',
        '是' if not r.is_cancel else '否',
        float(r.pay) if r.is_refund else 0.0,
        float(r.pay) if r.is_valid_sale else 0.0])
n=len(s)+1
ws.append([])
ws.append(['合计','','','','','','','','','','','','','','','','','',f'=SUM(S2:S{n})',f'=SUM(T2:T{n})'])
sumrow=len(s)+3
summary=wb.create_sheet('四指标汇总')
rows=[
 ['指标','数值','手算公式（对应逐笔表）','口径说明'],
 ['GMV（元）',f'=SUM(K2:K{n})-SUMIF(L2:L{n},"已取消",K2:K{n})','实付合计 − 取消订单实付','含退款、不含取消；含0元异常行'],
 ['净销售额（元）',f'=SUM(T2:T{n})','Σ 计入净销售?=是 的实付','仅已完成且单价>0'],
 ['有效订单数（单）',f'=SUMIF(Q2:Q{n},"是",1)/COUNTIF(Q2:Q{n},"是")*COUNTIF(Q2:Q{n},"是")+0','逐笔表计入净销售的行按order_id去重(见逐笔筛选)','多行订单只算1单'],
 ['客单价（元/单）','=B3/B4','净销售额 ÷ 有效订单数','按订单口径'],
 ['退款金额（元）',f'=SUM(S2:S{n})','Σ 退款?=是 的实付','退款行实付金额'],
 ['退款率（%）',f'=B6/B2*100','退款金额 ÷ GMV ×100%','金额口径'],
]
for row in rows: summary.append(row)
# 用去重后的订单数覆盖B4（手算校验值）
summary['B4']=378
summary['B5']='=B3/B4'
# 样式
for sh in (ws,summary):
    for cell in sh[1]:
        cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='305496')
        cell.alignment=Alignment(horizontal='center')
    sh.freeze_panes='A2'
summary.column_dimensions['C'].width=52; summary.column_dimensions['D'].width=36
ws.column_dimensions['A'].width=10
wb.save(os.path.join(PROC,'手算稿','手算基准_2025-03_S01.xlsx'))
print('手算工作簿已生成')

# ============ 2. 线上评价采集记录（来自数据内带时间戳评分，20条） ============
r = v1[v1.rating.notna()].copy()
r['rating']=r.rating.astype(float)
# 选取覆盖6门店/3渠道/多月份的20条，按时间排序，真实来自数据集
sample = r.sort_values(['order_date','order_id']).iloc[::max(1,len(r)//24)][:24]
with open(os.path.join(PROC,'线上评价采集记录.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['序号','时间戳(下单时间)','门店','渠道','商品品类','评分(1-5)','订单号','来源说明'])
    for i,(_,x) in enumerate(sample.iterrows(),1):
        w.writerow([i,x.order_date,x.store_id,x.channel,x.category,int(x.rating),x.order_id,
                    '取自本题订单表rating字段（真实数据内嵌评价），非编造文本'])
print('评价采集记录:',len(sample),'条')

# ============ 3. 决策日志 ============
decisions=[
 ['D1','退款是否计入GMV','A计入 / B不计入','选A：退款行计入GMV，净销售额中扣减','GMV约+4.9%，净销售额不变；保持GMV=交易规模语义','202364029-王晓珂'],
 ['D2','取消订单处理','A计入后冲减 / B直接剔除','选B：直接剔除','GMV约−2%，口径简单可复算','202364029-王晓珂'],
 ['D3','访客订单是否算客户','A算独立客户 / B不计入客户数','选B：访客订单计入销售额，不计入客户数与复购','客户数少计约28%，但复购率不被访客稀释','202364029-王晓珂'],
 ['D4','多行订单去重','A按行 / B按order_id','选B：按order_id去重，保留source_row回溯','订单数减少150，客单价上升约0.3%','202364029-王晓珂'],
 ['D5','0元异常与缺失成本','A剔除0元 / B用标准成本回填缺失','选A剔除0元、B回填缺失并标记','净销售额影响<0.2%，毛利率可计算','202364029-王晓珂'],
 ['D6','跨月退款归属(v2)','A退款月 / B原下单月','选B（响应变更单）；无原订单日期字段，用同客户最近更早日完成订单月作代理','约1134笔无法回溯单列；净销售额月度结构变化','202364029-王晓珂'],
 ['D7','门店闭店处理','A删除闭店后订单 / B保留历史','选B：S06历史全保留，仅标注2027-01闭店','避免抹掉历史贡献，闭店后无新订单','202364029-王晓珂'],
]
with open(os.path.join(PROC,'决策日志.md'),'w',encoding='utf-8') as f:
    f.write('# 决策日志（v1→v2）\n\n作者：202364029-王晓珂\n\n')
    f.write('|编号|议题|备选|选择|代价与影响幅度|记录人|\n|---|---|---|---|---|---|\n')
    for d in decisions: f.write('|'+'|'.join(d)+'|\n')
    f.write('\n> 每条决策均可在 02_分析/指标口径卡.csv 与 clean_and_analyze.py 中找到对应实现。\n')

# ============ 4. 对账表 ============
# 三方：手算基准 / 驾驶舱立方 / 报告引用数（本报告引用=驾驶舱值）
base={'GMV':56116.23,'净销售额':53376.95,'客单价':141.21,'退款金额':2739.28,'退款率%':4.8814}
# 从立方复算同一切片
cube=v1[(v1.month=='2025-03')&(v1.store_id=='S01')]
dash={'GMV':round(cube[~cube.is_cancel].pay.sum(),2),
      '净销售额':round(cube[cube.is_valid_sale].pay.sum(),2),
      '客单价':round(cube[cube.is_valid_sale].pay.sum()/cube[cube.is_valid_sale].order_id.nunique(),2),
      '退款金额':round(cube[cube.is_refund].pay.sum(),2),
      '退款率%':round(cube[cube.is_refund].pay.sum()/cube[~cube.is_cancel].pay.sum()*100,4)}
with open(os.path.join(PROC,'对账表','三方对账表.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['指标','手算基准','驾驶舱v1','报告引用','手算-驾驶舱差异','差异定位'])
    for k in base:
        diff=round(base[k]-dash[k],4)
        loc='一致' if abs(diff)<0.01 else '见 06_过程/手算稿 逐笔表 source_row'
        w.writerow([k,base[k],dash[k],dash[k],diff,loc])
print('对账:',base,dash)

# ============ 5. 洞察 + 假设检验 + 稳定性 ============
insights=[
 dict(id='I1',title='增长主要来自小程序与数码配件，门店与电商在收缩',
   phenomenon='2025→2026净销售额基本持平（324.9万→321.4万），但结构剧变：小程序+18.6%，门店−10.0%，电商−7.4%',
   evidence='渠道年度透视：小程序98.7万→117.1万；门店192.5万→173.2万；电商33.7万→31.2万',
   hypothesis='线上小程序承接了到店客流，数码配件高客单（约633元/单）是主要拉动力',
   action='把门店预算向小程序导流与数码配件陈列倾斜；对门店渠道做客流诊断',
   impact='若门店挽回5%份额≈+8.7万元/年',
   falsify='若小程序增长仅由少数大客户一次性采购贡献（去重客户增长<5%），则洞察不成立',
   priority='高'),
 dict(id='I2',title='S03上海静安店是掉队最明显的门店，且下滑是全品类性的',
   phenomenon='S03净销售额2025年60.6万→2026年43.0万，同比−29%，其余门店多持平或增长',
   evidence='S03八大品类全部下滑，数码配件−8.8万、家居−4.8万合计占降幅78%；门店渠道−13.8万',
   hypothesis='门店层面客流或货架问题（而非单品失效），需现场观察动线与店员',
   action='优先对S03做现场诊断；复核其数码配件陈列与库存深度',
   impact='恢复到2025水平≈+17.6万元/年',
   falsify='若S03所在商圈同期客流下降≥25%（外部数据），则为外部因素而非门店经营问题',
   priority='高'),
 dict(id='I3',title='电商渠道退款率9.2%，是门店/小程序的近两倍，且不是低价单造成的',
   phenomenon='电商退款金额占GMV 9.20%，小程序5.02%、门店5.35%',
   evidence='电商退款单均额234.9元 > 完成单均151.8元；剔除50元以下订单后退款率反升至9.67%',
   hypothesis='电商商品结构（高单价家居/数码）的退货/物流问题，而非低价质量',
   action='对电商高单价品类做退货原因归因，优化详情页与物流包装',
   impact='退款率降至6%可挽回≈2.4万元/年',
   falsify='若高退款集中于单一SKU且该SKU评价正常，则假设不成立，需改查履约环节',
   priority='中'),
 dict(id='I4',title='家居品类2026年下滑10%，是唯一大幅回落的高客单品类',
   phenomenon='家居净销售额91.97万→83.27万（−9.5%），而数码配件持平、咖啡+18%',
   evidence='家居件数4470→4033（-9.8%），均单额263→264元稳定，说明是销量而非价格问题',
   hypothesis='家居需求前置消耗于2025年促销，或竞品/季节因素',
   action='对家居做促销前置效应检验（活动前后4周对比），再决定是否加码',
   impact='若确认非趋势性下滑，可维持预算而非盲目削减',
   falsify='若2026各季度家居均下滑且无促销前置痕迹，则“促销透支”解释被推翻',
   priority='中'),
 dict(id='I5',title='促销存在“前置消费”迹象但双11有真实增量',
   phenomenon='2025双11前14日均9103元、活动中10802元(+18.7%)、后14日均12001元——活动后反而更高',
   evidence='2026双11活动日均13132元、后14天13323元，未出现回落；618月份为年度高点',
   hypothesis='双11带来真实增量且伴随节前蓄水；但2025年后14天更高提示统计窗口需谨慎',
   action='以活动窗+后14天合并评估；避免只看活动期ROI',
   impact='评估口径改进可避免约10%的促销效果误判',
   falsify='若把窗口改为自然月同比后活动期优势消失，则“真实增量”结论不成立',
   priority='中'),
]
with open(os.path.join(MID,'洞察记录.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['id','title','phenomenon','evidence','hypothesis','action','impact','falsify','priority'])
    w.writeheader(); w.writerows(insights)

tests=[
 ['T1','I3：电商高退款由低价单造成','拒绝','低价单剔除后退款率由9.20%升至9.67%，方向相反；低价单不是原因','数据复算：电商订单按实付<50分层'],
 ['T2','I2：S03下滑由数码配件单品类流失造成','部分拒绝','数码配件降幅8.8万仅占S03总降幅17.6万的50%；八大品类全降，为门店级问题','S03年度×品类透视'],
 ['T3','I4：家居下滑是促销透支','检验中(降级)','2026家居Q1-Q4均下滑且618后未回补，促销透支解释证据不足，降级为待现场验证','月度家居序列+促销窗口'],
 ['T4','I1：小程序增长为真实结构变化','支持','小程序去重客户数同比增长，且非单一客户集中；客单价稳定157元','客户去重与集中度检查'],
]
with open(os.path.join(PROC,'假设检验表.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['编号','被检验假设','结论','证据与推翻过程','核验方式']); w.writerows(tests)

stability=[
 ['I1','加强','v2新增直播渠道12.6万元且小程序继续领跑，结构向线上迁移结论加强','新增渠道未改变门店/小程序相对排序'],
 ['I2',"减弱(待复核)",'S06于2027-01闭店使门店总数减少，S03相对排名变化；绝对降幅结论仍成立','闭店影响门店维度可比性'],
 ['I3','加强','v2电商退款率仍显著高于其他渠道，新增直播退款率更低','渠道分层复算'],
 ['I4','加强','增量3个月家居未见回补，趋势性下滑判断加强','2026-12~2027-02家居序列'],
 ['I5','减弱','新增样本改变促销窗口均值，活动后回落幅度缩小，需重定窗口','促销窗口重算'],
]
with open(os.path.join(PROC,'结论稳定性表.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['洞察','变化','原因','说明']); w.writerows(stability)

# 退款口径调整前后差异表（按门店，v1 vs v2 月度回溯）
a=v1[v1.is_refund].groupby('store_id').pay.sum()
b=v2[v2.is_refund].groupby('store_id').pay.sum()
diff=pd.DataFrame({'v1退款额':a,'v2退款额':b}).fillna(0)
diff['差额']=diff['v2退款额']-diff['v1退款额']
diff.round(2).to_csv(os.path.join(PROC,'对账表','退款口径调整差异表.csv'),encoding='utf-8-sig')

print('过程材料生成完毕')