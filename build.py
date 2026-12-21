# Builds the keyword pages of cn.seoulclubs.kr from facts (src/lib/facts.ts on the main site).
import pathlib, html
M = "https://seoulclubs.kr/zh/blog/"
BASE = "https://cn.seoulclubs.kr"
CSS = open("index.html", encoding="utf-8").read().split("<style>")[1].split("</style>")[0]
INFO = """<table>
<tr><td>地址</td><td>首尔市瑞草区江南大路597（新沙站附近）</td></tr>
<tr><td>交通</td><td>地铁3号线 新沙站 4号出口 步行3分钟</td></tr>
<tr><td>营业时间</td><td>周二至周日 23:00–08:00，周一休息</td></tr>
<tr><td>门票</td><td>20,000韩元（只含入场）</td></tr>
<tr><td>VIP卡座</td><td>平日80万韩元起，周末150万韩元起（6–8人，含入场）</td></tr>
<tr><td>中文预约</td><td>微信 aksen1010（不需要韩国手机号）</td></tr>
</table>"""
PAGES = [
 ("shouer-yedian-tuijian", "首尔夜店推荐 2026：去之前要知道的6件事", "首尔夜店推荐：Club ACE Seoul 位于江南新沙站4号出口步行3分钟，周二至周日 23:00–08:00 营业。门票、卡座价格、证件和中文预约方法一次看懂。",
  [("首尔夜店推荐哪家？", "如果住在江南、新沙、狎鸥亭一带，Club ACE Seoul（原 RACE）走路就能到：新沙站4号出口步行3分钟。DJ 播放嘻哈和 EDM，一个人去也可以，人多的话先发人数。"),
   ("去之前要准备什么？", "外国人一定要带护照原件，照片和复印件不行。只限成年人，没有年龄上限。门口会按整体穿搭判断，拖鞋、短裤、帽子可能被拒。"),
   ("要不要提前预约？", "普通入场周末也建议先咨询，卡座一律先咨询。微信 aksen1010 可以用中文沟通。")],
  "best-clubs-seoul-how-to-choose", "首尔夜店推荐哪家？（官网完整版）"),
 ("jiangnan-yedian", "江南夜店推荐：新沙站 Club ACE Seoul 营业时间·价格·交通", "江南夜店推荐：Club ACE Seoul 在首尔江南大路597，新沙站4号出口步行3分钟。周二至周日营业，门票20,000韩元，VIP卡座平日80万韩元起。",
  [("江南夜店在哪里？", "Club ACE Seoul 在首尔瑞草区江南大路597，地铁3号线新沙站4号出口出来步行约3分钟，打车说“新沙站4号出口”即可。"),
   ("几点去比较好？", "营业时间是 23:00 到早上 08:00，周一休息。周末人多，卡座订得快，建议提前用微信问。"),
   ("可以刷卡吗？", "可以用韩国卡、海外卡（Visa、Mastercard、AMEX、JCB、银联）或转账。")],
  "gangnam-club-recommendations-2026", "江南夜店推荐（官网完整版）"),
 ("xiaofei-guize", "首尔夜店消费规则和价格表 2026：门票、卡座、酒水", "首尔夜店消费规则：Club ACE Seoul 门票20,000韩元只含入场；VIP卡座平日80万韩元起、周末150万韩元起，一桌6–8人含入场；酒水套餐40万韩元起。",
  [("门票多少钱？", "门票 20,000韩元，只含入场，不含酒水。"),
   ("卡座怎么算？", "VIP卡座平日 800,000韩元起，周末 1,500,000韩元起。一桌坐6–8人，价格里包含同行朋友的入场，包含的内容按预订金额不同。VIP沙发卡座价格相同。"),
   ("酒水呢？", "酒水套餐 400,000韩元起。没有包厢，也没有吧台座位。"),
   ("怎么付款？", "韩国卡、海外卡（Visa、Mastercard、AMEX、JCB、银联）、转账都可以。")],
  "seoul-club-prices-guide", "首尔夜店消费规则和价格表（官网完整版）"),
 ("chuanda", "韩国夜店穿搭：江南夜店进门前看这个", "韩国夜店穿搭：Club ACE Seoul 要求休闲正装以上，运动鞋可以，拖鞋/凉鞋、短裤、帽子可能被拒。冬天有地方寄存外套。",
  [("穿什么能进？", "休闲正装以上就可以，运动鞋可以穿。"),
   ("什么会被拒？", "拖鞋或凉鞋、短裤、帽子可能被拒。门口每晚按整体穿搭做最终判断，有时即使不在上面列表里也会被拒。"),
   ("冬天外套怎么办？", "冬天店里有地方可以寄存外套。")],
  "seoul-club-dress-code-guide", "韩国夜店穿搭（官网完整版）"),
 ("bengdi-gonglue", "首尔蹦迪攻略 2026：江南新沙站夜店一次看懂", "首尔蹦迪攻略：护照原件、穿搭、营业时间、门票和卡座价格、中文微信预约，Club ACE Seoul（原 RACE）新沙站4号出口步行3分钟。",
  [("第一次在首尔蹦迪要注意什么？", "带护照原件；穿休闲正装以上；周二至周日 23:00 以后营业，周一休息。"),
   ("音乐是什么风格？", "DJ 播放嘻哈和 EDM。"),
   ("一个人能去吗？", "一个人去也可以。人多的话没有固定人数上限，先在微信发人数。")],
  "seoul-bengdi-guide-2026", "首尔蹦迪攻略（官网完整版）"),
 ("nianling", "韩国夜店年龄要求多大？30岁、40岁能去吗", "韩国夜店年龄：Club ACE Seoul 只限成年人，没有年龄上限，30岁、40岁以上也可以。外国人需带护照原件。",
  [("多大可以进？", "只限成年人。门口查验证件，外国人请带护照原件。"),
   ("超过30岁能去吗？", "可以。没有年龄上限，30岁、40岁以上都欢迎。门口仍会按整体穿搭判断。")],
  "seoul-club-age-limit-19-vs-21", "韩国夜店年龄要求（官网完整版）"),
 ("kuanian-shengdan", "首尔跨年夜去哪里？2026平安夜·圣诞节·跨年夜江南夜店营业", "首尔跨年夜和圣诞节：Club ACE Seoul 12月24日、25日、31日照常营业 23:00–08:00，跨年夜零点倒数。卡座订得快，价格比平时略高。",
  [("节日营业吗？", "12月24日平安夜、12月25日圣诞节、12月31日跨年夜照常营业，23:00–08:00。"),
   ("跨年夜有什么？", "跨年夜有零点倒数。"),
   ("要提前订吗？", "这几天卡座订得快，价格比平时略高，请提早在微信发日期和人数。")],
  "seoul-new-years-eve-club-2026", "首尔跨年夜去哪里？（官网完整版）"),
]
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
for slug, title, desc, qa, full, fulltitle in PAGES:
    more = "".join(f'<li><a href="/{s}/">{html.escape(t)}</a></li>' for s, t, *_ in PAGES if s != slug)
    body = "\n".join(f"<h2>{html.escape(q)}</h2>\n<p>{html.escape(a)}</p>" for q, a in qa)
    p = pathlib.Path(slug); p.mkdir(exist_ok=True)
    (p / "index.html").write_text(TPL.format(canon=f"{BASE}/{slug}/", title=html.escape(title), desc=html.escape(desc), css=CSS, qa=body, info=INFO,
        full=M + full, fulltitle=html.escape(fulltitle), more=more), encoding="utf-8")
# home links to every keyword page
idx = open("index.html", encoding="utf-8").read()
block = "<h2>常见问题</h2>\n<ul>" + "".join(f'<li><a href="/{s}/">{html.escape(t)}</a></li>' for s, t, *_ in PAGES) + "</ul>\n"
if "<h2>常见问题</h2>" not in idx:
    idx = idx.replace("<h2>首尔夜店攻略（官网中文文章）</h2>", block + "\n<h2>首尔夜店攻略（官网中文文章）</h2>")
    open("index.html", "w", encoding="utf-8").write(idx)
urls = [BASE + "/"] + [f"{BASE}/{s}/" for s, *_ in PAGES]
open("sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc><lastmod>2026-12-22</lastmod></url>\n" for u in urls) + "</urlset>\n")
print(len(urls), "urls")
