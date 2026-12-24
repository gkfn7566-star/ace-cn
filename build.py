# Builds the keyword pages of cn.seoulclubs.kr from facts (src/lib/facts.ts on the main site).
import html, os, pathlib, re
from datetime import datetime, timedelta, timezone
# Year-end copy takes itself down: weekly/season_end.py rebuilds this site on 2026-12-26 and 2027-01-01.
KST = timezone(timedelta(hours=9))
NOW = datetime.fromisoformat(os.environ["ACE_NOW"]) if "ACE_NOW" in os.environ else datetime.now(KST)
SEASON = {"xmas": NOW < datetime(2026, 12, 26, 8, tzinfo=KST), "yearend": NOW < datetime(2027, 1, 1, 8, tzinfo=KST)}
YEAR_END = SEASON["yearend"]
M = "https://seoulclubs.kr/zh/blog/"
BASE = "https://cn.seoulclubs.kr"
CSS = open("index.html", encoding="utf-8").read().split("<style>")[1].split("</style>")[0]
INFO = """<table>
<tr><td>地址</td><td>首尔市瑞草区江南大路597（新沙站附近）</td></tr>
<tr><td>交通</td><td>地铁3号线 新沙站 4号出口 步行3分钟</td></tr>
<tr><td>营业时间</td><td>周二至周日 23:00–08:00，周一休息</td></tr>
<tr><td>门票</td><td>每人 ₩20,000（只含入场）</td></tr>
<tr><td>VIP卡座</td><td>平日 ₩800,000 起，周末 ₩1,500,000 起（6–8人，含入场）</td></tr>
<tr><td>整瓶酒</td><td>₩400,000 起</td></tr>
<tr><td>中文预约</td><td>微信 aksen1010（不需要韩国手机号）</td></tr>
</table>"""
PAGES = [
 ("shouer-yedian-tuijian", "首尔夜店推荐 2026：去之前要知道的4件事", "首尔夜店推荐：Club ACE Seoul 在江南，从新沙站4号出口步行约3分钟，周二至周日 23:00–08:00 营业。门票、卡座价格、证件和中文预约方法一次看懂。",
  [("首尔夜店推荐哪家？", "如果住在江南、新沙、狎鸥亭一带，去 Club ACE Seoul（原 RACE）很方便：从地铁3号线新沙站4号出口步行约3分钟。DJ 播放嘻哈和 EDM，一个人去也可以，人多的话先发人数。"),
   ("江南、弘大、梨泰院怎么选？", "想订卡座、打扮得讲究一点去江南；预算有限、想多逛几家去弘大；想认识各国朋友去梨泰院。",
    (["区域", "音乐和客群", "价格水平"],
     ["江南（江南站、论岘、新沙）", "大型主厅，EDM、Big Room、嘻哈；客人打扮讲究", "通常最高。Club ACE Seoul 门票 ₩20,000，卡座 ₩800,000 起"],
     ["弘大", "大学区，年轻随性；嘻哈、EDM、独立音乐", "通常最便宜"],
     ["梨泰院", "国籍最多元；House、Techno、嘻哈", "中等"])),
   ("去之前要准备什么？", "外国人一定要带护照原件，照片和复印件不行。只限成年人，没有年龄上限。门口会按整体穿搭判断，拖鞋、短裤、帽子可能被拒。"),
   ("要不要提前预约？", "普通入场也建议先咨询或预约，周末更要提早；卡座一律先咨询。微信 aksen1010 可以用中文沟通。")],
  "best-clubs-seoul-how-to-choose", "首尔夜店推荐哪家？（官网完整版）"),
 ("jiangnan-yedian", "江南夜店推荐：新沙站 Club ACE Seoul 营业时间·价格·交通", "江南夜店推荐：Club ACE Seoul 在首尔江南大路597，新沙站4号出口步行3分钟。周二至周日营业，门票20,000韩元，VIP卡座平日80万韩元起。",
  [("江南夜店在哪里？", "Club ACE Seoul 在首尔瑞草区江南大路597，地铁3号线新沙站4号出口出来步行约3分钟，打车说“新沙站4号出口”即可。"),
   ("几点去比较好？", "营业时间是 23:00 到早上 08:00，周一休息。周末人多，卡座订得快，建议提前用微信问。"),
   ("可以刷卡吗？", "可以用韩国卡、海外卡（Visa、Mastercard、AMEX、JCB、银联）或转账。")],
  "gangnam-club-recommendations-2026", "江南夜店推荐（官网完整版）"),
 ("xiaofei-guize", "首尔夜店消费规则和价格表 2026：门票、卡座、酒水", "首尔夜店消费规则：江南 Club ACE Seoul（原 RACE）门票每人₩20,000，只含入场；VIP卡座平日₩800,000起、周末₩1,500,000起，6–8人含入场；整瓶酒₩400,000起。店方价格，2026年12月24日核对。",
  [("首尔夜店怎么收费？", "有两种方式：付门票进场，在吧台点酒；或者提前预订卡座，卡座价格已含入场。卡座价格是起步价，包含什么按预订金额而定。" + ("12月24日、25日和31日卡座比平时略贵。" if YEAR_END else ""),
    (["项目", "价格", "包含什么"],
     ["普通入场（门票）", "每人 ₩20,000", "只含入场，酒水在吧台点、另外付费"],
     ["VIP卡座（平日）", "每桌 ₩800,000 起", "6–8人，含全员入场和专属服务员"],
     ["VIP卡座（周末）", "每桌 ₩1,500,000 起", "6–8人，含全员入场和专属服务员"],
     ["VIP沙发卡座", "与VIP卡座同价", "全场只有3张"],
     ["整瓶酒", "每瓶 ₩400,000 起", "店内酒单的单瓶价格"])),
   ("平日价和周末价分别是哪几天？", "周二、周三、周四和周日晚上是平日价，卡座 ₩800,000 起；周五和周六晚上是周末价，₩1,500,000 起。如果周日当天或第二天是韩国公共假日，也按周末价计算。周一休息。"),
   ("人均消费大概多少？", "只看金额，普通入场更便宜。如果想有座位、人数又在6人左右，含入场、费用还能平摊的卡座也值得考虑。",
    (["人数", "方式", "合计", "人均"],
     ["2人", "普通入场", "₩40,000", "₩20,000＋酒水"],
     ["6人", "VIP卡座（平日）", "₩800,000 起", "约 ₩133,000 起"],
     ["8人", "VIP卡座（平日）", "₩800,000 起", "₩100,000 起"],
     ["6人", "VIP卡座（周末）", "₩1,500,000 起", "₩250,000 起"],
     ["8人", "VIP卡座（周末）", "₩1,500,000 起", "₩187,500 起"])),
   ("一瓶酒多少钱？", "整瓶酒 ₩400,000 起，下面摘自店内酒单。没有包间，也没有吧台座位；不订卡座也可以在吧台点酒。",
    (["酒水", "价格"],
     ["酩悦香槟 Moët & Chandon", "₩400,000"], ["杰克丹尼蜂蜜 Jack Daniel's Honey", "₩400,000"], ["格兰菲迪12年 Glenfiddich 12", "₩700,000"],
     ["尊尼获加蓝牌 Johnnie Walker Blue", "₩1,200,000"], ["唐胡里奥1942 Don Julio 1942", "₩1,200,000"], ["巴黎之花美丽时光 Perrier-Jouët Belle Epoque", "₩1,500,000"],
     ["唐培里侬 Dom Pérignon Luminous", "₩2,000,000"], ["黑桃A金瓶 Armand de Brignac Gold", "₩2,500,000"])),
   ("怎么付款？", "可以刷银联、Visa、Mastercard、AMEX、JCB，也可以用韩国本地卡或银行转账。咨询时不会在线上收费。")],
  "seoul-club-prices-guide", "首尔夜店消费规则和价格表（官网完整版）"),
 ("ruchang-fei", "首尔夜店入场费和着装要求 2026：门票₩20,000，穿什么能进", "首尔夜店入场费：江南 Club ACE Seoul（原 RACE）每人₩20,000，所有人统一，只含入场。着装 smart casual（得体休闲）以上，运动鞋可以。外国客人要带护照原件。",
  [("江南、弘大、梨泰院的入场费和着装有什么不同？", "通常江南最贵、也最看重穿着；弘大最便宜、最随意；梨泰院居中。弘大和梨泰院的门票因店、因日期而不同，去之前最好先向那家店确认。",
    (["区域", "入场费", "着装要求"],
     ["江南：Club ACE Seoul", "每人 ₩20,000，所有人统一", "smart casual 以上。运动鞋可以；拖鞋、凉鞋、短裤、帽子可能被拒"],
     ["弘大", "通常比江南便宜", "穿着随意的人多"],
     ["梨泰院", "通常介于两者之间", "比较自由"])),
   ("门票包含酒水吗？", "不包含。₩20,000 只含入场，酒水在吧台点、另外付费。订 VIP 卡座的话，6–8人的入场已经含在卡座价格里。"),
   ("门口要看什么证件？", "仅限成年人入场，所有客人都要查验带照片的证件。外国客人必须带护照原件，手机照片和复印件都不行。")],
  "seoul-club-entry-fee-guide", "首尔夜店入场费和着装要求（官网完整版）"),
 ("kaidao-zaoshang", "首尔开到早上的夜店 2026：江南新沙，晚上11点开到早上8点", "首尔哪家夜店开到早上？江南 Club ACE Seoul（原 RACE）周二至周日 23:00 开门，营业到次日早上8点，周一休息。凌晨1点到3点人最多，地铁首班车大约在凌晨5点半。",
  [("每天都开到早上8点吗？", "周二到周日都是。" + ("2026年12月24日、25日、31日和2027年1月1日也是同样的时间，31日当晚跨年零点有倒数。" if YEAR_END else ""),
    (["星期", "营业时间", "提示"],
     ["周一", "休息", "每周固定店休"],
     ["周二至周四", "23:00–次日08:00", "人比周末少"],
     ["周五、周六", "23:00–次日08:00", "人最多，建议提前咨询或预约"],
     ["周日", "23:00–次日08:00", "第二天周一休息"])),
   ("有凌晨3点以后还营业的夜店吗？", "有。Club ACE Seoul 营业到早上8点，先在别处玩再过来也不用赶。普通入场也建议提前咨询或预约。"),
   ("早上怎么回酒店？", "地铁大约午夜停运，凌晨5点半左右恢复，步行约3分钟就到3号线新沙站4号出口。首班车之前一般坐出租车，用 Kakao T 输入酒店地址就能叫车。")],
  "seoul-club-open-until-morning", "首尔开到早上的夜店（官网完整版）"),
 ("chuanda", "韩国夜店穿搭：江南夜店进门前看这个", "韩国夜店穿搭：Club ACE Seoul 要求 smart casual（得体休闲）以上，运动鞋可以，拖鞋/凉鞋、短裤、帽子可能被拒。冬天有地方寄存外套。",
  [("穿什么能进？", "smart casual（得体休闲）以上就可以，运动鞋可以穿。"),
   ("什么会被拒？", "拖鞋或凉鞋、短裤、帽子可能被拒。门口每晚按整体穿搭做最终判断，有时即使不在上面列表里也会被拒。"),
   ("冬天外套怎么办？", "冬天店里有地方可以寄存外套。")],
  "seoul-club-dress-code-guide", "韩国夜店穿搭（官网完整版）"),
 ("bengdi-gonglue", "首尔蹦迪攻略 2026：江南新沙站夜店一次看懂", "首尔蹦迪攻略：护照原件、穿搭、营业时间、门票和卡座价格、中文微信预约，Club ACE Seoul（原 RACE）新沙站4号出口步行3分钟。",
  [("第一次在首尔蹦迪要注意什么？", "带护照原件；穿 smart casual（得体休闲）以上；周二至周日 23:00 以后营业，周一休息。"),
   ("音乐是什么风格？", "DJ 播放嘻哈和 EDM。"),
   ("一个人能去吗？", "一个人去也可以。人多的话没有固定人数上限，先在微信发人数。")],
  "seoul-bengdi-guide-2026", "首尔蹦迪攻略（官网完整版）"),
 ("nianling", "韩国夜店年龄要求多大？30岁、40岁能去吗", "韩国夜店年龄：Club ACE Seoul 只限成年人，没有年龄上限，30岁、40岁以上也可以。外国人需带护照原件。",
  [("多大可以进？", "只限成年人。门口查验证件，外国人请带护照原件。"),
   ("超过30岁能去吗？", "可以。没有年龄上限，30岁、40岁以上都欢迎。门口仍会按整体穿搭判断。")],
  "seoul-club-age-limit-19-vs-21", "韩国夜店年龄要求（官网完整版）"),
 ("kuanian-shengdan", "首尔跨年夜去哪里？2026平安夜·圣诞节·跨年夜江南夜店营业", "首尔跨年夜和圣诞节：Club ACE Seoul 12月24日、25日、31日和元旦（1月1日）照常营业 23:00–08:00，跨年夜零点倒数。24日、25日、31日卡座订得快，价格比平时略高。",
  [("节日营业吗？", "平安夜、圣诞节、跨年夜和元旦都照常营业，门票每人 ₩20,000。",
    (["日期", "营业时间", "提示"],
     ["12月24日（周四）平安夜", "23:00–次日08:00", "卡座比平时略贵"],
     ["12月25日（周五）圣诞节", "23:00–次日08:00", "卡座比平时略贵"],
     ["12月31日（周四）跨年夜", "23:00–次日08:00", "零点倒数，卡座比平时略贵"],
     ["1月1日（周五）元旦", "23:00–次日08:00", "照常营业"])),
   ("跨年夜有什么？", "跨年夜有零点倒数。"),
   ("要提前订吗？", "建议提前。12月24日、25日、31日卡座订得快，价格比平时略高；普通入场也最好先咨询。请提早在微信发日期和人数。")],
  "seoul-new-years-eve-club-2026", "首尔跨年夜去哪里？（官网完整版）"),
]
if not YEAR_END:  # the holiday page hands its visitors to the opening-hours page
    PAGES = [p for p in PAGES if p[0] != "kuanian-shengdan"]
TPL = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="applicable-device" content="pc,mobile">
<title>{title}</title>
<link rel="canonical" href="{canon}">
<meta name="description" content="{desc}">
<style>{css}</style>
</head>
<body>
<main>
<p><a href="/">Club ACE Seoul 首尔夜店</a></p>
<h1>{title}</h1>
<p>{desc}</p>
{qa}
<h2>基本信息</h2>
{info}
<a class="cta" href="{full}">{fulltitle}</a>
<h2>更多</h2>
<ul>{more}</ul>
<footer>Club ACE Seoul · 官网 <a href="https://seoulclubs.kr/zh">seoulclubs.kr</a> · 微信 aksen1010</footer>
</main>
</body>
</html>
"""
def answer(q, a, table=None):
    out = f"<h2>{html.escape(q)}</h2>\n<p>{html.escape(a)}</p>"
    if table:
        head, *rows = table
        cells = lambda tag, r: "<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in r) + "</tr>"
        out += '\n<div class="t"><table>\n<thead>' + cells("th", head) + "</thead>\n<tbody>" + "\n".join(cells("td", r) for r in rows) + "</tbody>\n</table></div>"
    return out
lastmod = dict(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", open("sitemap.xml", encoding="utf-8").read()))
def write(path, text, url):  # only a page whose text changed gets a new date
    p = pathlib.Path(path)
    if not p.exists() or p.read_text(encoding="utf-8") != text:
        p.write_text(text, encoding="utf-8", newline="\n")
        lastmod[url] = NOW.date().isoformat()
for slug, title, desc, qa, full, fulltitle in PAGES:
    more = "".join(f'<li><a href="/{s}/">{html.escape(t)}</a></li>' for s, t, *_ in PAGES if s != slug)
    body = "\n".join(answer(*x) for x in qa)
    pathlib.Path(slug).mkdir(exist_ok=True)
    write(f"{slug}/index.html", TPL.format(canon=f"{BASE}/{slug}/", title=html.escape(title), desc=html.escape(desc), css=CSS, qa=body, info=INFO,
        full=M + full, fulltitle=html.escape(fulltitle), more=more), f"{BASE}/{slug}/")
if not YEAR_END:
    pathlib.Path("kuanian-shengdan/index.html").write_text(f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>Club ACE Seoul</title><link rel="canonical" href="{BASE}/kaidao-zaoshang/"><meta http-equiv="refresh" content="0; url=/kaidao-zaoshang/"></head><body><a href="/kaidao-zaoshang/">首尔开到早上的夜店</a></body></html>\n', encoding="utf-8", newline="\n")
# home links to every keyword page
idx = open("index.html", encoding="utf-8").read()
for name, on in SEASON.items():
    if not on:
        idx = re.sub(rf"<!--{name}-->.*?<!--/{name}-->\n?", "", idx, flags=re.S)
block = "<h2>常见问题</h2>\n<ul>" + "".join(f'<li><a href="/{s}/">{html.escape(t)}</a></li>' for s, t, *_ in PAGES) + "</ul>\n"
MARK = "<h2>首尔夜店攻略（官网中文文章）</h2>"
start = idx.index("<h2>常见问题</h2>") if "<h2>常见问题</h2>" in idx else idx.index(MARK)
write("index.html", idx[:start] + block + "\n" + idx[idx.index(MARK):], BASE + "/")
urls = [BASE + "/"] + [f"{BASE}/{s}/" for s, *_ in PAGES]
open("sitemap.xml", "w", encoding="utf-8", newline="\n").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc><lastmod>{lastmod[u]}</lastmod></url>\n" for u in urls) + "</urlset>\n")
print(len(urls), "urls")
