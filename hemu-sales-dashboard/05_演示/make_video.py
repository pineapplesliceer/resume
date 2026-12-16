# -*- coding: utf-8 -*-
"""生成 3-5 分钟演示视频（MP4，中文配音 + 画面演示）。作者：202364029-王晓珂
画面使用真实驾驶舱截图与报告图表；配音使用系统中文语音合成；字幕逐页标注。"""
import os, subprocess, shutil
import pyttsx3
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CHART = os.path.join(ROOT,'04_报告','图表')
PROC = os.path.join(ROOT,'06_过程')
OUT = os.path.join(ROOT,'05_演示')
TMP = os.path.join(OUT,'_tmp')
os.makedirs(TMP, exist_ok=True)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

W,H = 1280,720
font_path = r'C:\Windows\Fonts\msyh.ttc'
def font(sz): return ImageFont.truetype(font_path, sz)

def text_wrapped(draw, text, x, y, maxw, fnt, fill, lh=None):
    lh = lh or (fnt.size + 8)
    line=''; yy=y
    for ch in text:
        if ch=='\n':
            draw.text((x,yy),line,font=fnt,fill=fill); line=''; yy+=lh; continue
        test=line+ch
        if draw.textlength(test,font=fnt)>maxw and line:
            draw.text((x,yy),line,font=fnt,fill=fill); line=ch; yy+=lh
        else: line=test
    if line: draw.text((x,yy),line,font=fnt,fill=fill); yy+=lh
    return yy

def slide_bg(title, kicker='禾木生活 · 销售经营分析驾驶舱'):
    im=Image.new('RGB',(W,H),(15,23,36)); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,72],fill=(24,35,56))
    d.text((44,20),kicker,font=font(16),fill=(147,164,191))
    d.text((44,88),title,font=font(32),fill=(230,237,247))
    d.line([44,140,W-44,140],fill=(43,59,85),width=2)
    d.text((44,H-40),'202364029 王晓珂 ｜ 题目C ｜ 仅用于课程分析',font=font(14),fill=(110,128,155))
    return im,d

def make_slide(idx, title, bullets, chart=None, screenshot=None, imgfit=True):
    im,d = slide_bg(title)
    ty=170
    if chart or screenshot:
        # 左侧文字，右侧图片
        for b in bullets:
            ty=text_wrapped(d,b,44,ty,520,font(17),(220,230,245),lh=28)+10
        path = chart or screenshot
        pic=Image.open(path).convert('RGBA')
        if imgfit:
            pic.thumbnail((650,470))
        px = W-44-pic.width; py = 165+(470-pic.height)//2
        bg=Image.new('RGBA',pic.size,(255,255,255,255)); bg.alpha_composite(pic)
        im.paste(bg.convert('RGB'),(px,py))
    else:
        for b in bullets:
            ty=text_wrapped(d,b,60,ty,1120,font(20),(220,230,245),lh=34)+16
    p=os.path.join(TMP,f'slide_{idx:02d}.png'); im.save(p); return p

# 截图：用 playwright 截取驾驶舱登录与首页
from playwright.sync_api import sync_playwright
html=os.path.abspath(os.path.join(ROOT,'03_应用','index.html')).replace('\\','/')
shot_login=os.path.join(TMP,'shot_login.png'); shot_main=os.path.join(TMP,'shot_main.png'); shot_v2=os.path.join(TMP,'shot_v2.png')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True)
    pg=b.new_page(viewport={'width':1280,'height':720})
    pg.goto('file:///'+html)
    pg.screenshot(path=shot_login)
    pg.fill('#pw','hemu2026'); pg.click('button:has-text("登 录")'); pg.wait_for_timeout(1200)
    pg.screenshot(path=shot_main)
    pg.click('#b2'); pg.wait_for_timeout(800)
    pg.screenshot(path=shot_v2)
    b.close()

slides = [
  dict(title='禾木生活销售经营分析驾驶舱', bullets=[
    '汇报人：202364029 王晓珂',
    '数据范围：2024-12 — 2026-11（24个月）',
    '第三步增量：至 2027-02，含直播渠道与 S06 闭店',
    '本演示展示：登录 → 四类筛选联动 → 六图一表 → 洞察与变更响应',
    '所有数字均可由脚本与明细复现'], screenshot=shot_login),
  dict(title='一、问题与方法：口径先行', bullets=[
    '管理层三问：增长来自哪里？哪些门店/品类掉队？客户与复购如何变化？',
    '三步任务：口径与人工基准 → 驾驶舱与对账 → 变更响应',
    '清洗：删除150行整行重复；访客、退款、取消分别标记；0元与缺失成本处理',
    '8张口径卡覆盖退款归属、访客订单、门店归属、取消订单与跨月退款',
    '手算2025年3月S01四指标，与驾驶舱对账误差为0'], chart=os.path.join(CHART,'图1_月度销售趋势.png')),
  dict(title='二、驾驶舱演示：登录与四类筛选联动', bullets=[
    '单文件 HTML，双击即可离线打开，数据内嵌',
    '演示账号 202364029 / 口令 hemu2026（前端教学演示）',
    '起始月、结束月、门店、渠道、品类五类控件联动',
    'KPI、6张图与明细表数据同源，任一数字可回溯到订单行'], screenshot=shot_main),
  dict(title='三、总体经营表现：总量持平，结构迁移', bullets=[
    '全周期净销售额 675.2 万元，GMV 715.6 万元，退款率 5.64%',
    '2025年 324.86 万 → 2026年 321.44 万，总量基本持平',
    '小程序 +18.6%，门店 −10.0%，电商 −7.4%',
    '数码配件占 49.1%，家居占 27.0%，高客单品类贡献主要金额',
    '结论：增长来自结构迁移而非规模扩张'], chart=os.path.join(CHART,'图2_渠道净销售额对比.png')),
  dict(title='四、门店维度：S03 明显掉队', bullets=[
    'S01 +13.0%、S02 +15.0% 领跑；S03 上海静安店 −29.0%',
    'S03 八大品类全部下滑，数码配件与家居合计占降幅 77%',
    '门店渠道减少 13.8 万元，呈全渠道下滑',
    '判断：门店级客流或运营问题，而非单一商品失效',
    '证伪条件：若商圈客流同期下降≥25%，则为外部因素'], chart=os.path.join(CHART,'图4_门店同比.png')),
  dict(title='五、渠道退款：直觉被数据推翻', bullets=[
    '电商退款率 9.20%，门店 5.35%，小程序 5.02%',
    '假设检验 T1：低价劣质商品导致高退款 → 被拒绝',
    '退款单均额 234.9 元高于完成单均 151.8 元',
    '剔除 50 元以下订单后退款率反升至 9.67%',
    '修正结论：高单价家居/数码的退货与物流问题'], chart=os.path.join(CHART,'图5_渠道退款率.png')),
  dict(title='六、品类与客户：家居回落、复购稳定', bullets=[
    '家居 −9.5%：件数 −9.8% 而均单额稳定，属销量问题',
    '咖啡 +18.0%，低客单品类中少见亮点',
    '2025年可识别客户复购率 76.2%',
    '访客订单 12,410 单、194.2 万元，必须单列，否则复购率被稀释约 28%',
    '评分仅 3—5 分，存在样本选择偏差，已在报告标注'], chart=os.path.join(CHART,'图6_品类增长率.png')),
  dict(title='七、五条洞察与证伪条件', bullets=[
    'I1 增长来自结构迁移；I2 S03 全品类性下滑；I3 电商退款非低价单所致',
    'I4 家居下滑属销量问题；I5 双11有增量但评估口径需谨慎',
    '每条洞察含现象—证据—原因假设—行动建议—预期影响—证伪条件',
    '检验4条：T1拒绝、T2部分拒绝、T3降级待验证、T4支持',
    '被推翻结论如实保留，不删除'], chart=os.path.join(CHART,'图3_品类结构占比.png')),
  dict(title='八、第三步变更响应：v2 驾驶舱', bullets=[
    '新增直播渠道 3 个月贡献 12.6 万元，占比约 1.9%',
    'S06 自 2027-01 闭店，历史订单全部保留',
    '退款归属改为回溯原下单月：无退款日期字段，采用代理规则',
    '1,187 笔无法回溯者单列保留退款月，差异表已提交',
    '稳定性：3条加强、2条减弱、0条反转'], screenshot=shot_v2),
  dict(title='九、结论与建议', bullets=[
    '资源向小程序与数码配件倾斜；优先现场诊断 S03',
    '电商高单价品类做退货归因，目标退款率 <6%',
    '家居做促销前置检验后再决定加码；促销评估用活动窗+后14日合并',
    '局限：无退款日期、客户快照、评分偏差、无外部数据',
    '所有数字可复现：手算稿、对账表、脚本、驾驶舱、报告一一对应'], chart=os.path.join(CHART,'图1_月度销售趋势.png')),
]

narration = [
 '大家好，我是202364029王晓珂。今天汇报题目C，禾木生活销售经营分析驾驶舱。数据覆盖24个月，第三步新增三个月数据，包含直播渠道与闭店门店。本演示将展示登录、四类筛选联动、六图一表，以及洞察与变更响应。',
 '首先看问题与方法。管理层关心增长来源、掉队门店品类与客户复购。我们按口径与人工基准、驾驶舱与对账、变更响应三步推进。清洗删除150行整行重复，访客、退款、取消分别标记。八张口径卡覆盖四类关键问题。2025年3月S01四个指标手算后与驾驶舱对账，误差为零。',
 '现在演示驾驶舱。这是单文件HTML，双击即可离线打开。输入演示账号202364029与口令hemu2026登录。起始月、结束月、门店、渠道、品类五类控件联动，KPI、六张图与明细表数据同源，任一数字都可回溯到订单行。',
 '总体表现：全周期净销售额675.2万元，GMV715.6万元，退款率5.64%。2025到2026总量基本持平，但小程序增长18.6%，门店下降10%，电商下降7.4%。数码配件占49.1%，是绝对主力。结论是增长来自结构迁移而非规模扩张。',
 '门店维度。S01和S02领跑，S03上海静安店同比下降29%，是掉队最明显的门店。拆解发现S03八大品类全部下滑，数码配件与家居合计占降幅77%，门店渠道减少13.8万元。这指向门店级客流或运营问题，而非单一商品失效。证伪条件是若商圈客流下降超过25%，则为外部因素。',
 '渠道退款率。电商9.2%，接近门店与小程序的两倍。我们检验了低价劣质商品导致高退款的假设，结果被数据拒绝：退款单均额234.9元高于完成单均151.8元，剔除50元以下订单后退款率反而升到9.67%。修正结论是高单价家居与数码品类的退货和物流问题。',
 '品类与客户。家居下降9.5%，件数下降但均单额稳定，属于销量问题。咖啡逆势增长18%。2025年可识别客户复购率76.2%。访客订单必须单列，否则复购率会被稀释约28%。评分只有3到5分，存在样本选择偏差，已在报告中标注。',
 '五条洞察分别是结构迁移、S03全品类下滑、电商退款非低价单所致、家居销量问题、双11增量与口径。每条都包含现象、证据、原因假设、行动建议、预期影响与证伪条件。我们检验了四条假设，一条拒绝、一条部分拒绝、一条降级、一条支持，被推翻的结论如实保留。',
 '第三步变更响应。v2驾驶舱纳入直播渠道，三个月贡献12.6万元。S06从2027年1月闭店，历史订单保留。退款归属改为回溯原下单月，由于没有退款日期字段，采用代理规则，1187笔无法回溯的单列。结论稳定性为三条加强、两条减弱、零条反转。',
 '最后是结论与建议。资源向小程序与数码配件倾斜，优先现场诊断S03；电商高单价品类做退货归因，目标退款率低于6%；家居做促销前置检验；促销评估用活动窗加后14日合并口径。局限包括无退款日期、客户快照、评分偏差与无外部数据。所有数字都可以由手算稿、对账表、脚本、驾驶舱和报告一一复现。谢谢。',
]

# 语音合成
engine=pyttsx3.init()
engine.setProperty('voice','HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_ZH-CN_HUIHUI_11.0')
engine.setProperty('rate',195)
wavs=[]
for i,txt in enumerate(narration):
    w=os.path.join(TMP,f'voice_{i:02d}.wav')
    engine.save_to_file(txt,w); wavs.append(w)
engine.runAndWait()
print('语音合成完成',len(wavs))

# 生成幻灯片与分段视频
segments=[]
for i,(sl,voice) in enumerate(zip(slides,wavs)):
    img=make_slide(i,sl['title'],sl['bullets'],chart=sl.get('chart'),screenshot=sl.get('screenshot'))
    # 每段时长 = 音频时长 + 0.6s
    import wave
    with wave.open(voice) as wf: dur=wf.getnframes()/wf.getframerate()
    dur=max(dur+0.6, 16)
    seg=os.path.join(TMP,f'seg_{i:02d}.mp4')
    cmd=[FFMPEG,'-y','-loop','1','-i',img,'-i',voice,'-c:v','libx264','-tune','stillimage',
         '-pix_fmt','yuv420p','-vf','scale=1280:720','-c:a','aac','-b:a','128k','-t',str(dur),
         '-shortest',seg,'-loglevel','error']
    subprocess.run(cmd,check=True)
    segments.append(seg)
    print('段',i,'时长',round(dur,1),'s')

# 拼接
listfile=os.path.join(TMP,'list.txt')
open(listfile,'w').write(''.join(f"file '{s.replace(chr(92),'/')}'\n" for s in segments))
final=os.path.join(OUT,'演示视频.mp4')
subprocess.run([FFMPEG,'-y','-f','concat','-safe','0','-i',listfile,'-c','copy',final,'-loglevel','error'],check=True)
print('视频生成:',final,round(os.path.getsize(final)/1024/1024,1),'MB')

# 时长
r=subprocess.run([FFMPEG,'-i',final],capture_output=True,text=True)
for line in r.stderr.splitlines():
    if 'Duration' in line: print(line.strip())
shutil.rmtree(TMP)
