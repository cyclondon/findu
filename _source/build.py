#!/usr/bin/env python3
"""Builds the FindU site: Chinese pages at the root, English pages in /en/, blog in /blog/.
Run: python3 src/build.py   (from /home/claude/findu). Output goes to ./dist
Change SITE once the real domain is bought."""
import json, re, shutil, os
from pathlib import Path
from bs4 import BeautifulSoup

SITE = "https://findu.hk"          # placeholder domain: change before going live
GA_ID = ""                          # Google Analytics 4 measurement ID, e.g. "G-XXXXXXX"
GSC_TOKEN = ""                      # Google Search Console HTML-tag verification code
TODAY = "2026-12-10"
WA = "https://wa.me/85261427288"
ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "src" / "parts"
OUT = ROOT / "dist"
part = lambda n: (P / f"{n}.html").read_text()

# ---------------------------------------------------------------- shared chrome
FONT = "https://fonts.googleapis.com/css2?family=Noto+Sans+HK:wght@400;700;900&display=swap"
ICON = '<svg width="30" height="30" viewBox="0 0 64 64" aria-hidden="true"><path d="M32 4C20.4 4 11 13.4 11 25c0 15.8 21 35 21 35s21-19.2 21-35C53 13.4 43.6 4 32 4z" fill="#f26b1d"/><circle cx="32" cy="25" r="11" fill="#fff"/><path d="M26.5 25.5l4 4 7.5-8" fill="none" stroke="#0f1d33" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

EXTRA_CSS = """<style>
img{height:auto}
@media(max-width:760px){.bar .nav a{padding:10px 2px}}
@media(max-width:420px){.bar{gap:8px}.logo{font-size:18px;gap:6px}.logo svg{width:24px;height:24px}.bar .btn{padding:6px 12px;font-size:14px;min-height:40px}.lang{min-width:40px;height:40px}}
@media(max-width:760px){.bar{flex-wrap:wrap;row-gap:6px}.bar .nav{display:flex;order:5;width:100%;gap:16px;overflow-x:auto;padding:2px 0 4px;scrollbar-width:none}.nav a{white-space:nowrap;font-size:15px}}
.nav a[aria-current=page]{color:#fff;box-shadow:inset 0 -3px var(--or)}
.lang{display:inline-grid;place-items:center;text-decoration:none}
.foot{background:#08111f;color:#9fb0c4;font-size:14px;padding:36px max(5vw,16px) 28px}
.foot .wrap{display:grid;gap:18px}.foot nav{display:flex;flex-wrap:wrap;gap:10px 22px}.foot a{color:#d6dfeb;text-decoration:none;font-weight:700}.foot a:hover{color:#fff}
.more{margin-top:26px;text-align:center}
.crumb{font-size:14px;color:var(--mut);margin-bottom:14px}.crumb a{color:inherit}
.pagehead{background:var(--navy);color:#fff;padding:clamp(36px,5vw,72px) max(5vw,16px)}.pagehead h1{font-size:clamp(32px,5vw,54px);font-weight:900}.pagehead p{color:#c9d5e4;font-size:18px;max-width:60ch;margin:14px 0 0}.pagehead .crumb{color:#9fb0c4}
.faq details{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 20px;margin-top:12px}.faq summary{font-weight:900;font-size:18px;cursor:pointer}.faq details p{margin:10px 0 0;color:var(--mut)}
.faq details p a{color:var(--or);font-weight:700}
</style>"""

def head(lang, title, desc, path, alts, schema, extra=""):
    canon = SITE + "/" + path.replace("index.html", "")
    alt = "".join(f'<link rel="alternate" hreflang="{h}" href="{SITE}/{p.replace("index.html","")}">' for h, p in alts)
    if alts:
        alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}/{dict(alts)["zh-HK"].replace("index.html","")}">'
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schema)
    GSC = f'<meta name="google-site-verification" content="{GSC_TOKEN}">' if GSC_TOKEN else ""
    GA = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA_ID}")</script>') if GA_ID else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}" data-l="{'en' if lang=='en' else 'zh'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">{alt}
<meta property="og:type" content="website"><meta property="og:site_name" content="搵到你 FindU"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/img/og.jpg"><meta property="og:locale" content="{'en_HK' if lang=='en' else 'zh_HK'}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f1d33">{GSC}
<link rel="apple-touch-icon" href="@R@img/apple-touch-icon.png">{GA}
<link rel="icon" href="@R@img/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="{FONT}" onload="this.onload=null;this.rel='stylesheet'"><noscript><link rel="stylesheet" href="{FONT}"></noscript>
{ld}
{part('base_css').replace('</style></head><body>','</style>')}
{part('bar_css')}
{EXTRA_CSS}{extra}
<style>:root{{--orx:#c2410c;--ort:light-dark(#c2410c,#ff8a4c)}}.btn,.pl .offer{{background:var(--orx)}}.work .wk a.go,.post a,.post .crumb a,.faq details p a,.res b,.post tbody th{{color:var(--ort)}}.pagehead .crumb a{{color:#ffb98c}}</style>
</head><body>"""

NAV = [("work.html", "作品", "Our work"), ("index.html#plans", "套餐", "Plans"), ("faq.html", "常見問題", "FAQ"), ("blog/index.html", "文章", "Articles (中文)")]

def bar(cur, lang_href):
    links = ""
    for href, zh, en in NAV:
        full = "@R@" + (href if href.startswith("blog") else "@L@" + href)
        ac = ' aria-current="page"' if cur == href else ""
        links += f'<a href="{full}"{ac}><span class="zh">{zh}</span><span class="en">{en}</span></a>'
    return f"""<header class="bar">
 <a class="logo" href="@R@@L@index.html">{ICON}<span>搵到你 <em>FindU</em></span></a>
 <nav class="nav" aria-label="Main">{links}</nav>
 <a class="lang" href="{lang_href}" hreflang="{{other}}"><span class="zh" lang="en">EN</span><span class="en" lang="zh-HK">中</span></a>
 <a class="btn" href="{WA}">WhatsApp</a>
</header>"""

FOOT = f"""<footer class="foot"><div class="wrap">
 <nav aria-label="Footer"><a href="@R@@L@index.html"><span class="zh">首頁</span><span class="en">Home</span></a><a href="@R@@L@work.html"><span class="zh">作品</span><span class="en">Our work</span></a><a href="@R@@L@index.html#plans"><span class="zh">套餐價錢</span><span class="en">Plans and prices</span></a><a href="@R@@L@faq.html"><span class="zh">常見問題</span><span class="en">FAQ</span></a><a href="@R@blog/index.html"><span class="zh">文章</span><span class="en">Articles (中文)</span></a><a href="@R@index.html" lang="zh-HK">中文</a><a href="@R@en/index.html" lang="en">English</a><a href="{WA}">WhatsApp 6142 7288</a></nav>
 <div>© 2026 搵到你 FindU · <span class="zh">香港師傅、工程公司及小店網頁設計</span><span class="en">Website design for Hong Kong trades, contractors and small shops</span></div>
</div></footer>"""

VIDEO_JS = """<script>{
const vs=[...document.querySelectorAll('video[data-auto]')];
if(matchMedia('(prefers-reduced-motion:reduce)').matches){vs.forEach(v=>{v.controls=true;v.preload='metadata'})}
else if('IntersectionObserver'in window){const io=new IntersectionObserver(es=>es.forEach(e=>{const v=e.target;if(e.isIntersecting){v.play().catch(()=>{})}else v.pause()}),{rootMargin:'200px 0px',threshold:.15});vs.forEach(v=>io.observe(v))}
const en=document.documentElement.dataset.l==='en';
document.addEventListener('click',e=>{const a=e.target.closest('a[href*="wa.me"]');if(a&&window.gtag)gtag('event','whatsapp_click',{link_text:a.textContent.trim().slice(0,40),page_path:location.pathname})});
document.querySelectorAll('[data-gal]').forEach(g=>{const img=g.querySelector('img'),bs=[...g.nextElementSibling.querySelectorAll('button')];let i=0;
 const go=n=>{i=(n+bs.length)%bs.length;const b=bs[i];img.src=b.dataset.src;img.alt=img.dataset.alt+': '+b.dataset.en;g.querySelector('.gi').textContent=i+1;g.querySelector('.gl').textContent=en?b.dataset.en:b.dataset.zh;bs.forEach((x,j)=>x.setAttribute('aria-current',j===i));const nx=new Image();nx.src=bs[(i+1)%bs.length].dataset.src};
 bs.forEach((b,j)=>b.onclick=()=>go(j));g.querySelector('.gp').onclick=()=>go(i-1);g.querySelector('.gn').onclick=()=>go(i+1);
 let x0=null;g.addEventListener('pointerdown',e=>x0=e.clientX);g.addEventListener('pointerup',e=>{if(x0!==null&&Math.abs(e.clientX-x0)>40)go(i+(e.clientX<x0?1:-1));x0=null});if(en)go(0)});
}</script>"""

# ---------------------------------------------------------------- data
ORG = {"@type": "ProfessionalService", "@id": SITE + "/#org", "name": "搵到你 FindU", "alternateName": "FindU",
       "url": SITE + "/", "telephone": "+852 6142 7288", "image": SITE + "/img/og.jpg", "logo": SITE + "/img/icon.svg",
       "description": "香港師傅、工程公司及小店網頁設計：手機版網站、WhatsApp 查詢、Google 商家檔案、中英文版。",
       "areaServed": {"@type": "Place", "name": "Hong Kong"}, "address": {"@type": "PostalAddress", "addressCountry": "HK"},
       "priceRange": "HK$980–4,800", "knowsLanguage": ["zh-HK", "en"],
       "contactPoint": {"@type": "ContactPoint", "telephone": "+852 6142 7288", "contactType": "sales", "availableLanguage": ["Cantonese", "English"]},
       "makesOffer": [
           {"@type": "Offer", "name": "基本套餐：一頁網站", "price": "3000", "priceCurrency": "HKD", "description": "開業優惠價，原價 HK$3,800，一次性"},
           {"@type": "Offer", "name": "標準套餐：多頁網站", "price": "4800", "priceCurrency": "HKD", "description": "開業優惠價，原價 HK$6,800，一次性"},
           {"@type": "Offer", "name": "月費跟進：網站加社交媒體", "priceCurrency": "HKD", "priceSpecification": {"@type": "UnitPriceSpecification", "price": "980", "priceCurrency": "HKD", "unitText": "MONTH"}}]}

FAQ = [  # (zh q, zh a, en q, en a)  first four also appear on the home page
 ("整網站要幾錢？有冇隱藏收費？", "開業優惠：一頁網站 HK$3,000（原價 HK$3,800），多頁網站 HK$4,800（原價 HK$6,800），一次性收費。之後每年寄存及保養 HK$800；網域按實際成本由你支付，一個 .com 大約每年 HK$100–200。想我哋每月幫你更新同出帖，可以揀月費跟進 HK$980 / 月。",
  "How much does a website cost? Any hidden fees?", "Launch offer: a one-page site is HK$3,000 (usually HK$3,800) and a multi-page site HK$4,800 (usually HK$6,800), paid once. After that, hosting and upkeep is HK$800 a year, and you pay for the domain at cost (a .com is about HK$100–200 a year). If you want us to update the site and post for you every month, Monthly care is HK$980 a month."),
 ("我唔識電腦，得唔得？", "完全唔使識。你只需要 WhatsApp 相同資料俾我哋，其他我哋搞掂。",
  "I'm not good with computers. Is that OK?", "No problem at all. Just WhatsApp us your photos and details; we do the rest."),
 ("我已經有 Facebook 專頁，仲使唔使網站？", "好多客人係用 Google 搵師傅。網站同 Google 商家檔案令你喺搜尋同地圖都出現，Facebook 可以繼續用，兩樣互相連結。詳細可以睇<a href=\"@R@blog/facebook-or-website.html\">呢篇文章</a>。",
  "I already have a Facebook page. Do I still need a site?", "Many customers search on Google. A site and Business Profile put you in search results and on Maps, and we link them to your Facebook page."),
 ("客人喺 Google 搵唔搵到我？", "我哋會幫你設定 Google 商家檔案、網頁標題同描述、網站地圖，並將網站提交俾 Google。排名要時間累積，冇人可以保證第一位；但有網站、有相、有服務地區，客人搜尋「地區 + 服務」時就有機會搵到你。",
  "Will customers find me on Google?", "We set up your Google Business Profile, page titles and descriptions and a sitemap, and submit the site to Google. Rankings build over time and nobody can promise first place, but with a site, photos and service areas you can show up when people search for your service in their district."),
 ("之後想改資料點算？", "WhatsApp 我哋就得。月費跟進套餐包更新相片同資料。",
  "How do I change things later?", "Just WhatsApp us. Photo and detail updates are included in Monthly care."),
 ("一頁網站同多頁網站有咩分別？", "一頁網站將服務、完工相、服務地區同 WhatsApp 掣放喺同一頁，啱啱開始、服務簡單嘅師傅最啱。多頁網站每項服務、每類工程都有自己一頁，內容多啲，喺 Google 搜尋唔同服務時亦多啲機會出現。",
  "What's the difference between a one-page and a multi-page site?", "A one-page site puts your services, job photos, service areas and WhatsApp button on a single page: ideal if you're starting out or offer a few services. A multi-page site gives each service and type of job its own page, so there is more to show and more chances to appear when people search for different services."),
 ("網站有冇中英文？", "兩個套餐都包中文版同英文版，各自有自己嘅網址，Google 搜尋中文或英文都搵到。",
  "Do I get Chinese and English?", "Both plans include a Chinese and an English version, each with its own address, so the site can be found in Chinese and English searches."),
 ("網域同寄存係咩？", "網域即係你嘅網址，例如 yourshop.com，費用按實際成本由你支付。寄存即係將網站放上網，連保安證書（https）同保養，每年 HK$800，我哋全部幫你搞掂。",
  "What are the domain and hosting?", "The domain is your web address, such as yourshop.com, and you pay for it at cost. Hosting puts the site online, with the security certificate (https) and upkeep, for HK$800 a year. We set it all up for you."),
 ("幾耐可以上線？", "視乎網站大細同你幾快俾齊相同資料。收齊資料後我哋會先整初稿俾你睇，你話啱先上線。",
  "How long until it's live?", "It depends on the size of the site and how quickly you send photos and details. Once we have them, we show you a draft first, and it goes live when you're happy."),
 ("可唔可以加網上報價或者設計工具？", "可以。例如我哋幫升威整嘅浴屏網站，客人可以揀款、設定尺寸同玻璃，即時預覽，再一撳 WhatsApp 送出。WhatsApp 我哋傾你想要嘅功能。",
  "Can you add online quotes or a design tool?", "Yes. The shower-screen site we built for LE-RELAX lets customers choose a model, set the size and glass, preview it live and send it by WhatsApp. Tell us what you need."),
 ("我做邊行都整得？", "鋁窗、裝修、水電、玻璃、冷氣、傢俬訂造、維修師傅、小店都得。上面「即刻試」可以揀你嘅行業睇效果。",
  "Which trades do you work with?", "Aluminium windows, renovation, plumbing and electrical, glass, air-conditioning, custom furniture, repair work and small shops. Use \"Try it\" on the home page to see your trade."),
]

def faq_html(items, title=True):
    h = '<div class="faq">' + ('<h2><span class="zh">常見問題</span><span class="en">FAQ</span></h2>' if title else "")
    for zq, za, eq, ea in items:
        h += f'<details><summary><span class="zh">{zq}</span><span class="en">{eq}</span></summary><p><span class="zh">{za}</span><span class="en">{ea}</span></p></details>'
    return h + "</div>"

def faq_schema(lang):
    strip = lambda s: re.sub(r"<[^>]+>", "", s)
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": (q if lang == "zh" else eq), "acceptedAnswer": {"@type": "Answer", "text": strip(a if lang == "zh" else ea)}}
        for q, a, eq, ea in FAQ]}

# ---------------------------------------------------------------- work
w = part("work")
cards = re.findall(r'  <article class="wk">.*?</article>', w, re.S)
RESULT = ('<p class="res"><b>163</b><span class="zh"> 個 WhatsApp 查詢・4 星期</span><span class="en"> WhatsApp enquiries in 4 weeks</span></p>')
cards[0] = cards[0].replace('<div class="tags">', RESULT + '<div class="tags">', 1)
DETAIL = [
 ("網站上線之後，每星期訪客由約 50 人升到超過 400 人。每個產品頁都有 WhatsApp 掣同目錄下載，中英文各有一套網址。", "After launch, weekly visitors grew from about 50 to over 400. Every product page has a WhatsApp button and a catalogue download, with separate Chinese and English addresses."),
 ("客人自己揀款、輸入闊度高度、揀玻璃同框色，即時睇到效果，再一撳將設定 WhatsApp 過嚟，師傅唔使逐樣再問。", "Customers choose a model, enter the width and height, pick the glass and frame colour, see it instantly, then send the whole spec by WhatsApp, so nobody has to ask the same questions again."),
 ("業主可以按地區搵會員公司，亦可以核實工程公司係咪會員；另有換窗指南，教業主換窗前要問咩。", "Homeowners can find member companies by district and check whether a contractor is a member, and there is a guide to what to ask before replacing windows."),
 ("為 IG Reels 同 Facebook 而設嘅直度短片，全部動畫製作，中英文字幕，配埋帖文同 hashtag。", "Vertical videos made for Instagram Reels and Facebook, fully animated, with Chinese and English captions plus post text and hashtags."),
 ("用手機玩嘅品牌小遊戲，例如「颱風大作戰」：玩家幫窗頂住颱風，玩完自然記得你個品牌。", "Branded phone games such as Typhoon Defence, where players hold windows against a typhoon and remember the brand afterwards."),
]
work_css = part("work_css") + ("<style>.shot video.sq{object-fit:contain;object-position:center}.shot:has(video.sq){background:#e1e0db}"
  ".gal{touch-action:pan-y}.gal img{transition:opacity .2s}.gnav{position:absolute;top:50%;translate:0 -50%;width:40px;height:40px;border-radius:50%;border:0;background:#0f1d33cc;color:#fff;font-size:24px;line-height:1;cursor:pointer;display:grid;place-items:center}.gp{left:10px}.gn{right:10px}"
  ".gcap{font-variant-numeric:tabular-nums}.gth{display:flex;gap:6px;padding:8px 10px;background:light-dark(#e9eef5,#0e1a2e);overflow-x:auto;scrollbar-width:none}"
  ".gth button{flex:1 0 54px;padding:0;border:2px solid transparent;border-radius:6px;overflow:hidden;background:none;cursor:pointer;opacity:.6}.gth button[aria-current=true]{border-color:var(--or);opacity:1}.gth img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;object-position:top}"
  ".res{margin:0;font-weight:700}.res b{color:var(--or);font-size:22px}.wk .more-tx{color:var(--mut);font-size:15px;margin:0}</style>")

def work_cards(idx, detail=False):
    out = []
    for i in idx:
        c = cards[i]
        if detail:
            zh, en = DETAIL[i]
            c = c.replace('<div class="tags">', f'<p class="more-tx"><span class="zh">{zh}</span><span class="en">{en}</span></p><div class="tags">', 1)
        out.append(c)
    return "\n".join(out)

GET = part("get").replace('<section class="band">', '<section class="band" id="included">').replace("一個掣轉語言，外國客都睇得明。", "中文、英文各有一版，外國客都睇得明。").replace("One button switches language for English-speaking customers.", "Separate Chinese and English versions for every customer.")

# ---------------------------------------------------------------- blog
POSTS = [
 dict(slug="website-price-hong-kong", title="香港小店整網站要幾錢？設計費、寄存、網域一次講清楚",
  desc="香港小店、師傅整網站要幾錢？比較網頁設計公司、Wix 等自助平台同 FindU 嘅收費，講清楚設計費、每年寄存、網域同隱藏收費要留意咩。",
  body="""
<p>好多師傅同小店老闆第一句都係問：「整個網站要幾錢？」答案可以由每月一百幾十蚊到幾萬蚊都有，分別在於邊個做、做幾多頁、之後每年仲要俾咩錢。呢篇文章將香港常見嘅三種做法攤開嚟比較。</p>
<h2>三種整網站方法</h2>
<table><thead><tr><th>做法</th><th>大約價錢</th><th>適合</th></tr></thead><tbody>
<tr><td>網頁設計公司</td><td>一頁網站大約 HK$3,000–15,000，多頁網站再貴啲</td><td>預算充足、要特別功能</td></tr>
<tr><td>Wix 等自助建站平台</td><td>按年付款大約每月 HK$150–310，即每年約 HK$1,600–3,700</td><td>有時間自己砌、自己改</td></tr>
<tr><td>搵到你 FindU</td><td>一頁網站 HK$3,000、多頁網站 HK$4,800（開業優惠，一次性），寄存保養每年 HK$800</td><td>冇時間、唔想自己搞嘅師傅同小店</td></tr>
</tbody></table>
<p>自助平台表面最平，但要自己揀範本、影相、寫字、設定 Google；而且好多推廣價續期時會貴幾倍。網頁設計公司做得專業，但一頁網站報價由幾千到過萬都有，要問清楚包咩。</p>
<h2>除咗設計費，仲有咩錢要俾？</h2>
<ul>
<li><b>網域（網址）：</b>例如 yourshop.com，一個 .com 大約每年 HK$100–200。</li>
<li><b>寄存：</b>將網站放上網嘅費用，通常連保安證書（https）。</li>
<li><b>改嘢費：</b>上線之後加相、改電話、加服務，有啲公司逐次收費。</li>
<li><b>續期價：</b>第一年平，第二年先發現貴咗，係最常見嘅「伏」。</li>
</ul>
<h2>報價時要問嘅 5 條問題</h2>
<ol>
<li>價錢包幾多頁？有冇手機版？</li>
<li>每年寄存同網域幾錢？第二年會唔會加價？</li>
<li>上線之後改資料點收費？</li>
<li>會唔會幫我開 Google 商家檔案？</li>
<li>有冇中文同英文版？</li>
</ol>
<h2>我哋點收費</h2>
<p>搵到你 FindU 專做師傅同小店網站，價錢全部寫明：一頁網站開業優惠 HK$3,000（原價 HK$3,800），多頁網站 HK$4,800（原價 HK$6,800），之後每年寄存及保養 HK$800，網域按實際成本由你支付。想每月有人幫你更新同出帖，可以揀月費跟進 HK$980。詳情睇<a href="@R@index.html#plans">套餐</a>。</p>
""", related=["contractor-website-checklist", "le-relax-case-study"]),
 dict(slug="google-business-profile", title="Google 商家檔案點開？師傅 6 步教學，等客人喺 Google 地圖搵到你",
  desc="Google 商家檔案（Google My Business）免費，教你 6 步設定：商家名稱、類別、服務範圍、相片、商家說明同驗證，等客人喺 Google 搜尋同地圖搵到你。",
  body="""
<p>客人搵師傅，好多時會喺 Google 打「地區 + 服務」，例如「沙田 換窗」、「觀塘 水電師傅」。搜尋結果頂部嘅地圖同商家資料，就係來自 <b>Google 商家檔案</b>（以前叫 Google My Business）。開一個係免費嘅，下面 6 步教你點做。</p>
<h2>1. 喺 Google 開商家檔案</h2>
<p>用你嘅 Google 帳戶去 Google 商家檔案網站，按「新增商家」。如果搵到你間舖已經有資料，可以申請聲明擁有權。</p>
<h2>2. 商家名稱照實寫</h2>
<p>用你招牌或者商業登記上嘅名。Google 規定名稱唔可以加宣傳標語或者多餘字眼，否則有機會被停權。「陳師傅鋁窗工程」可以，「陳師傅鋁窗工程・全港最平・即日上門」就唔得。</p>
<h2>3. 揀啱類別</h2>
<p>主要類別揀最貼近你生意嘅一項，例如「承建商」、「窗戶安裝服務」、「水喉匠」，之後可以再加副類別。</p>
<h2>4. 有舖定上門服務？</h2>
<p>有門市接待客人就填地址；如果你冇舖、主要上門做嘢，可以設定為<b>區域服務商家</b>，唔顯示地址，只列出你服務嘅地區，例如沙田、大埔、馬鞍山。</p>
<h2>5. 加相同商家說明</h2>
<p>放完工相、門市外觀同團隊相，客人一眼就認得你。商家說明最多 750 個半形字元，寫清楚你做咩、做咗幾多年、有咩特別；唔好放網址，亦唔好寫推廣或價錢。</p>
<h2>6. 驗證，然後連埋網站同 WhatsApp</h2>
<p>Google 會要求驗證，例如錄一段影片證明你真係做呢門生意。驗證完成後，記得填網站網址同電話，客人睇到就可以直接撳入你網站或者搵你。</p>
<h2>有商家檔案，點解仲要網站？</h2>
<p>商家檔案只係一張「名片」，位置有限。網站可以放晒你所有服務、完工相、服務地區同常見問題，Google 亦會參考網站內容嚟判斷你做咩。兩樣一齊用效果最好。我哋每個網站套餐都包埋幫你設定 Google 商家檔案，<a href="@R@index.html#plans">睇套餐</a>。</p>
""", related=["contractor-website-checklist", "facebook-or-website"]),
 dict(slug="facebook-or-website", title="有 Facebook 專頁，仲使唔使整網站？",
  desc="已經有 Facebook 專頁，師傅同小店仲需要網站嗎？比較 Facebook 同自己網站喺 Google 搜尋、信任感同控制權上嘅分別，以及點樣兩樣一齊用。",
  body="""
<p>好多師傅會話：「我有 Facebook 專頁啦，仲使唔使整網站？」Facebook 啱同熟客保持聯絡、出最新工程相；但當一個<b>新客</b>想搵師傅，佢通常會先 Google。</p>
<h2>Facebook 做唔到嘅嘢</h2>
<ul>
<li><b>Google 搜尋：</b>Facebook 帖文好難喺「地區 + 服務」嘅搜尋出現；網站每頁都可以寫清楚你做咩、喺邊區做。</li>
<li><b>第一印象：</b>客人入到你 Facebook，可能首先見到幾個月前嘅帖；網站可以將最好嘅完工相、服務同聯絡方法排好晒。</li>
<li><b>屬於你自己：</b>Facebook 改規則、專頁觸及率跌，你控制唔到；網站同網址係你自己嘅。</li>
<li><b>一撳 WhatsApp：</b>網站可以喺每一頁放 WhatsApp 掣，客人連訊息都預填好。</li>
</ul>
<h2>兩樣一齊用最好</h2>
<p>最理想嘅做法係：Facebook 同 Instagram 出新相、新片，吸引人；網站做「門面」，收集 Google 搜尋嚟嘅新客；Google 商家檔案就幫你喺地圖出現。三樣互相連結，客人點樣搵都搵到你。</p>
<h2>真實例子</h2>
<p>升威 LE-RELAX 本身有社交媒體，新網站上線後 4 星期，網站仍然收到 163 個 WhatsApp 查詢。<a href="@R@blog/le-relax-case-study.html">睇完整個案</a>。</p>
""", related=["le-relax-case-study", "google-business-profile"]),
 dict(slug="le-relax-case-study", title="個案：升威新網站 4 星期收到 163 個 WhatsApp 查詢",
  desc="鋁門窗廠商升威 LE-RELAX 新網站上線後，每星期訪客由約 50 人升到超過 400 人，4 星期收到 163 個 WhatsApp 查詢。睇吓網站做咗咩。",
  body="""
<p>升威 LE-RELAX 係一間 1986 年開始嘅鋁門窗同玻璃廠商。佢哋 2026 年 10 月初推出新網站，以下係上線後嘅真實數字，來自網站嘅 Google Analytics，WhatsApp 查詢數字經升威職員核實。</p>
<h2>數字</h2>
<table><tbody>
<tr><th>163</th><td>個 WhatsApp 查詢，2026 年 11 月中至 12 月 9 日 4 星期內收到，大約每日 6 個</td></tr>
<tr><th>1 / 8</th><td>同一段時間 1,377 位訪客之中，大約每 8 個就有 1 個 WhatsApp 查詢</td></tr>
<tr><th>50 → 400+</th><td>每星期訪客由上線第一個星期約 50 人，升到兩個月後每星期超過 400 人</td></tr>
<tr><th>2,400</th><td>2026 年 9 月至 12 月瀏覽網站嘅人</td></tr>
</tbody></table>
<h2>網站做咗啲咩</h2>
<ul>
<li><b>每頁都有 WhatsApp 掣：</b>客人唔使抄電話，一撳就傳訊息。</li>
<li><b>中英文各有一版：</b>各自有網址，中文同英文搜尋都搵到。</li>
<li><b>產品分類清楚：</b>窗、門、玻璃各有自己一頁，配實物相同目錄下載。</li>
<li><b>門市同地圖：</b>列出門市地址同 Google 地圖，客人知道去邊度睇樣板。</li>
<li><b>手機優先：</b>大部分客人用手機睇，版面先為手機設計。</li>
</ul>
<h2>對師傅同小店有咩啟示？</h2>
<p>你唔需要一個好複雜嘅網站。最重要係：客人搜尋時搵到你、一眼睇明你做咩、睇到真實完工相，然後一撳就聯絡到你。呢啲正正係我哋每個網站都會做嘅嘢。</p>
<p>想睇升威網站同其他作品，可以去<a href="@R@work.html">作品</a>一頁；想睇你自己間舖個網站會係點，可以<a href="@R@index.html#try">即刻試</a>。</p>
""", related=["website-price-hong-kong", "facebook-or-website"]),
 dict(slug="contractor-website-checklist", title="師傅網站要有咩？8 樣令客人即刻 WhatsApp 你嘅內容",
  desc="鋁窗、裝修、水電、冷氣師傅網站應該放咩？8 樣必備內容：完工相、服務、服務地區、WhatsApp 掣、牌照認證、流程、常見問題同 Google 地圖。",
  body="""
<p>師傅網站唔使花巧，但要令客人喺幾秒內知道：你做咩、喺邊區做、做得好唔好、點搵你。以下 8 樣係我哋每個師傅網站都會放嘅內容。</p>
<h2>1. 真實完工相</h2>
<p>手機影已經夠用。施工前後對比相最有說服力，記得每張相寫埋係咩工程、喺邊區。</p>
<h2>2. 清楚嘅服務列表</h2>
<p>唔好只寫「各類工程」，要寫「換鋁窗」、「窗鉸維修」、「防水打膠」咁具體。客人 Google 嘅就係呢啲字。</p>
<h2>3. 服務地區</h2>
<p>列出你做開嘅地區，例如「沙田、大圍、馬鞍山、大埔」。客人搜尋「地區 + 服務」時，呢啲字幫你出現。</p>
<h2>4. 一撳 WhatsApp</h2>
<p>香港客人最慣用 WhatsApp。每一頁都要有 WhatsApp 掣，最好預填訊息，例如「你好，我想問換窗報價」。</p>
<h2>5. 牌照、認證同保養</h2>
<p>有註冊、測試證書或者保養期，就要寫出嚟，呢啲係客人揀師傅時最重視嘅信心保證。</p>
<h2>6. 做嘢流程</h2>
<p>「WhatsApp 相 → 上門度尺 → 報價 → 施工 → 保養」，簡單幾步，客人就知道下一步係咩，唔怕中伏。</p>
<h2>7. 常見問題</h2>
<p>將客人成日問嘅嘢寫低：幾耐完工、要唔要預先俾錢、有冇保養。慳返你覆訊息嘅時間，亦有助 Google 搜尋。</p>
<h2>8. Google 地圖同商家檔案</h2>
<p>放埋地圖同 Google 商家檔案連結，客人可以睇評價、知道你喺邊。未開商家檔案？睇<a href="@R@blog/google-business-profile.html">6 步教學</a>。</p>
<h2>想睇你嘅網站會係點？</h2>
<p>喺首頁<a href="@R@index.html#try">即刻試</a>，打你間舖個名、揀行業同風格，就即刻睇到效果。</p>
""", related=["google-business-profile", "website-price-hong-kong"]),
]
P_BY = {p["slug"]: p for p in POSTS}

BLOG_CSS = """<style>
.post{max-width:760px;margin:0 auto;padding:clamp(28px,5vw,56px) max(5vw,16px) 20px;font-size:18px;line-height:1.85}
.post h1{font-size:clamp(30px,4.4vw,44px);font-weight:900;line-height:1.2}.post .meta{color:var(--mut);font-size:15px;margin-top:12px}
.post h2{font-size:clamp(22px,2.8vw,28px);font-weight:900;margin:38px 0 6px}.post p{margin:14px 0}.post a{color:var(--or);font-weight:700}
.post ul,.post ol{padding-left:1.3em}.post li{margin:8px 0}
.post table{width:100%;border-collapse:collapse;margin:20px 0;font-size:16px;line-height:1.6}.post th,.post td{border:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}.post thead th{background:var(--card)}.post tbody th{color:var(--or);font-size:22px;white-space:nowrap}
.cbox{background:var(--navy);color:#fff;border-radius:22px;padding:26px;margin:40px 0 10px;display:grid;gap:14px}.cbox p{margin:0;color:#c9d5e4}.cbox .btn{justify-self:start}
.rel{max-width:760px;margin:0 auto;padding:10px max(5vw,16px) 60px}.rel h2{font-size:22px;font-weight:900}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:16px;margin-top:16px}
.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;color:inherit;text-decoration:none}.card:hover{border-color:var(--or)}
.card h3{font-size:20px;font-weight:900;line-height:1.35}.card p{margin:8px 0 0;color:var(--mut);font-size:15px}
.table-scroll{overflow-x:auto}
</style>"""

# ---------------------------------------------------------------- page assembly
def strip_lang(html, lang):
    """Remove the other language's elements; keep scripts and styles untouched."""
    keep = []
    def stash(m):
        keep.append(m.group(0)); return f"<!--KEEP{len(keep)-1}-->"
    tmp = re.sub(r"<(script|style)\b.*?</\1>", stash, html, flags=re.S)
    soup = BeautifulSoup(tmp, "html.parser")
    drop = "en" if lang == "zh" else "zh"
    for el in soup.select("." + drop):
        el.decompose()
    for el in soup.select("." + ("zh" if lang == "zh" else "en")):
        cls = [c for c in el.get("class", []) if c not in ("zh", "en")]
        if cls: el["class"] = cls
        else: del el["class"]
    out = str(soup)
    return re.sub(r"<!--KEEP(\d+)-->", lambda m: keep[int(m.group(1))], out)

def write(rel, html, depth_prefix):
    html = html.replace("@R@", depth_prefix)
    f = OUT / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(html)

WAMSG = {"zh": {"starter": "你好，我想問基本套餐（一頁網站）", "standard": "你好，我想問標準套餐（多頁網站）", "monthly": "你好，我想問月費跟進套餐", "general": "你好，我想整網站"},
         "en": {"starter": "Hi, I'd like to ask about the Starter plan (one-page site)", "standard": "Hi, I'd like to ask about the Standard plan (multi-page site)", "monthly": "Hi, I'd like to ask about Monthly care", "general": "Hi, I'd like a website"}}
from urllib.parse import quote
def wa(html, lang):
    return re.sub(r"@WA:(\w+)@", lambda m: WA + "?text=" + quote(WAMSG[lang][m.group(1)]), html)

def page(lang, rel_name, title, desc, body, schema, cur, alts=True, extra_css=""):
    """rel_name: file name relative to the language root (index.html, work.html, faq.html)"""
    zh_path, en_path = rel_name, "en/" + rel_name
    path = zh_path if lang == "zh" else en_path
    R = "" if lang == "zh" else "../"
    L = "" if lang == "zh" else "en/"
    other = R + (en_path if lang == "zh" else zh_path)
    alt = [("zh-HK", zh_path), ("en", en_path)] if alts else []
    h = head("zh-HK" if lang == "zh" else "en", title, desc, path, alt, schema, extra_css)
    b = bar(cur, other).replace("{other}", "en" if lang == "zh" else "zh-HK")
    html = h + "\n" + b + "\n<main>\n" + body + "\n</main>\n" + FOOT + "\n" + VIDEO_JS + "\n</body></html>"
    html = wa(strip_lang(html, lang).replace("@L@", L), lang)
    write(path, html, R)

def bc(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + "/" + u} for i, (n, u) in enumerate(items)]}

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    for f in (ROOT / "img").iterdir():
        if f.name in USED_IMG: (OUT / "img").mkdir(exist_ok=True); shutil.copy(f, OUT / "img" / f.name)

    org = {"@context": "https://schema.org", **ORG}
    website = {"@context": "https://schema.org", "@type": "WebSite", "name": "搵到你 FindU", "url": SITE + "/", "inLanguage": ["zh-HK", "en"], "publisher": {"@id": SITE + "/#org"}}

    # ---- home
    home_work = part("work").split('<div class="work">')[0] + '<div class="work">\n' + work_cards([0, 1, 2]) + \
        '\n </div>\n <p class="more"><a class="btn" href="@R@@L@work.html"><span class="zh">睇全部作品 →</span><span class="en">See all our work →</span></a></p>\n</div></section>'
    home_work = home_work.replace('<p class="lede zh">真網站、真客，全部由我哋設計：由簡單一頁到網上設計工具、會員搜尋都做得到。</p>',
                                  '<p class="lede zh">真網站、真客，全部由我哋設計：鋁門窗廠商、浴屏網上設計工具、商會會員搜尋。</p>')
    faq_home = ('<section class="band" id="faq"><div class="wrap">' + faq_html(FAQ[:4]) +
                '<p class="more"><a class="ghost" href="@R@@L@faq.html"><span class="zh">睇全部常見問題 →</span><span class="en">All questions →</span></a></p></div></section>')
    body = "\n".join([part("hero"), part("proof"), part("try"), work_css, home_work, part("plans"), part("steps"), faq_home, part("cta"), part("script")])
    for lang in ("zh", "en"):
        page(lang, "index.html",
             "香港小店・師傅網頁設計｜一頁網站 HK$3,000 起｜搵到你 FindU" if lang == "zh" else "Websites for Hong Kong Trades & Shops from HK$3,000 | FindU",
             "幫香港師傅、工程公司同小店整網站：手機版、一撳 WhatsApp、Google 地圖同商家檔案、中英文版。開業優惠一頁網站 HK$3,000。WhatsApp 6142 7288。" if lang == "zh"
             else "Websites for Hong Kong tradesmen and small shops: mobile-first, one-tap WhatsApp, Google Maps, Chinese and English. One-page site from HK$3,000.",
             body, [org, website], "index.html")

    # ---- work
    head_w = ('<section class="pagehead"><div class="wrap"><div class="crumb"><a href="@R@@L@index.html"><span class="zh">首頁</span><span class="en">Home</span></a> › <span class="zh">作品</span><span class="en">Our work</span></div>'
              '<h1><span class="zh">網頁設計作品</span><span class="en">Our website design work</span></h1>'
              '<p><span class="zh">鋁門窗廠商網站、浴屏網上設計工具、商會會員搜尋、宣傳短片同網頁小遊戲：全部係真客、真網站，可以撳入去睇。</span><span class="en">A windows maker\'s main site, an online shower-screen designer, an association member search, promo videos and web games: all real clients and live sites you can visit.</span></p></div></section>')
    wbody = head_w + "\n" + work_css + '\n<section class="band"><div class="wrap"><h2><span class="zh">全部作品</span><span class="en">All projects</span></h2><div class="work">\n' + work_cards(range(5), True) + "\n</div></div></section>\n" + GET + "\n" + part("cta")
    for lang in ("zh", "en"):
        page(lang, "work.html", "網頁設計作品：鋁門窗、浴屏、商會網站｜搵到你 FindU" if lang == "zh" else "Our Work: Websites, Design Tools and Promo Videos | FindU",
             "搵到你 FindU 嘅網頁設計作品：升威 LE-RELAX 鋁門窗網站（4 星期 163 個 WhatsApp 查詢）、浴屏網上設計工具、香港鋁門窗同業聯會網站、宣傳短片同小遊戲。" if lang == "zh"
             else "Sites we built: LE-RELAX windows (163 WhatsApp enquiries in 4 weeks), an online shower-screen designer, the HKAWDA association site, promo videos and games.",
             wbody, [bc([("搵到你 FindU" if lang == "zh" else "FindU", "" if lang == "zh" else "en/"), ("作品" if lang == "zh" else "Our work", ("" if lang == "zh" else "en/") + "work.html")])], "work.html")

    # ---- faq
    head_f = ('<section class="pagehead"><div class="wrap"><div class="crumb"><a href="@R@@L@index.html"><span class="zh">首頁</span><span class="en">Home</span></a> › <span class="zh">常見問題</span><span class="en">FAQ</span></div>'
              '<h1><span class="zh">整網站常見問題</span><span class="en">Website questions, answered</span></h1>'
              '<p><span class="zh">價錢、網域、寄存、幾耐上線、Google 搵唔搵到：一次答晒。仲有問題？直接 WhatsApp 我哋。</span><span class="en">Prices, domains, hosting, timing and Google: all answered here. Anything else? WhatsApp us.</span></p></div></section>')
    fbody = head_f + '\n<section class="band"><div class="wrap" style="max-width:860px">' + faq_html(FAQ, title=False) + "</div></section>\n" + part("cta")
    for lang in ("zh", "en"):
        page(lang, "faq.html", "整網站常見問題：價錢、網域、寄存、幾耐上線｜搵到你 FindU" if lang == "zh" else "Website FAQ: Prices, Domains, Hosting, Timing | FindU",
             "香港小店同師傅整網站常見問題：一頁網站幾錢、每年寄存同網域費用、幾耐上線、Google 搵唔搵到、中英文版。" if lang == "zh"
             else "Common questions from Hong Kong trades and small shops about websites: prices, yearly hosting and domain costs, timing, Google and Chinese/English versions.",
             fbody, [faq_schema(lang)], "faq.html")

    # ---- blog (Chinese only)
    def blog_page(rel, title, desc, body, schema, cur):
        R = "../"
        h = head("zh-HK", title, desc, rel, [], schema, BLOG_CSS)
        b = bar(cur, R + "en/index.html").replace("{other}", "en")
        html = h + "\n" + b + "\n<main>\n" + body + "\n</main>\n" + FOOT + "\n</body></html>"
        html = wa(strip_lang(html, "zh").replace("@L@", ""), "zh")
        write(rel, html, R)

    card = lambda p: f'<a class="card" href="@R@blog/{p["slug"]}.html"><h3>{p["title"]}</h3><p>{p["desc"]}</p></a>'
    idx_body = ('<section class="pagehead"><div class="wrap"><div class="crumb"><a href="@R@index.html">首頁</a> › 文章</div><h1>小店網站同網上搵客文章</h1>'
                '<p>寫俾香港師傅、工程公司同小店老闆：整網站要幾錢、Google 商家檔案點開、網站要放咩，全部用廣東話講清楚。</p></div></section>'
                '<section class="band"><div class="wrap"><div class="cards">' + "".join(card(p) for p in POSTS) + "</div></div></section>")
    blog_page("blog/index.html", "小店網站同網上搵客文章｜搵到你 FindU", "香港師傅同小店網上搵客文章：整網站價錢、Google 商家檔案教學、師傅網站必備內容、真實個案。",
              idx_body, [{"@context": "https://schema.org", "@type": "Blog", "name": "搵到你 FindU 文章", "url": SITE + "/blog/", "inLanguage": "zh-HK", "publisher": {"@id": SITE + "/#org"},
                          "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": f"{SITE}/blog/{p['slug']}.html"} for p in POSTS]}], "blog/index.html")
    for p in POSTS:
        body = p["body"].replace("<table>", '<div class="table-scroll"><table>').replace("</table>", "</table></div>")
        art = (f'<article class="post"><div class="crumb"><a href="@R@index.html">首頁</a> › <a href="@R@blog/index.html">文章</a></div>'
               f'<h1>{p["title"]}</h1><p class="meta">搵到你 FindU · <time datetime="{TODAY}">2026 年 12 月 10 日</time></p>{body}'
               '<div class="cbox"><b style="font-size:22px">想客人喺 Google 搵到你？</b><p>一頁網站開業優惠 HK$3,000，包手機版、WhatsApp 掣、Google 商家檔案同中英文版。</p>'
               f'<a class="btn" href="{WA}?text={"%E4%BD%A0%E5%A5%BD%EF%BC%8C%E6%88%91%E6%83%B3%E6%95%B4%E7%B6%B2%E7%AB%99"}">WhatsApp 6142 7288</a></div></article>'
               '<section class="rel"><h2>相關文章</h2><div class="cards">' + "".join(card(P_BY[s]) for s in p["related"]) + "</div></section>")
        schema = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["desc"], "inLanguage": "zh-HK",
                   "datePublished": TODAY, "dateModified": TODAY, "image": SITE + "/img/og.jpg", "mainEntityOfPage": f"{SITE}/blog/{p['slug']}.html",
                   "author": {"@type": "Organization", "name": "搵到你 FindU", "url": SITE + "/"}, "publisher": {"@id": SITE + "/#org"}},
                  bc([("搵到你 FindU", ""), ("文章", "blog/"), (p["title"], f"blog/{p['slug']}.html")])]
        blog_page(f"blog/{p['slug']}.html", f'{p["title"]}｜搵到你 FindU', p["desc"], art, schema, "blog/index.html")

    # ---- 404, GitHub Pages files
    nf = ('<section class="pagehead"><div class="wrap"><h1><span class="zh">搵唔到呢一頁</span><span class="en">Page not found</span></h1>'
          '<p><span class="zh">條連結可能已經更改。返去首頁，或者直接 WhatsApp 我哋。</span><span class="en">The link may have changed. Go back home or WhatsApp us.</span></p>'
          '<p style="margin-top:24px"><a class="btn" href="/">首頁 Home</a></p></div></section>')
    h = head("zh-HK", "搵唔到呢一頁｜搵到你 FindU", "搵唔到呢一頁", "404.html", [], [], "").replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="x-canonical"')
    html = h + bar("", "/en/index.html").replace("{other}", "en") + "<main>" + nf + "</main>" + FOOT + "</body></html>"
    html = re.sub(r'(?:src|href)="@R@', lambda m: m.group(0).replace("@R@", "/"), strip_lang(html, "zh").replace("<h1><span>", "<h1><span>"))
    write("404.html", html.replace("@L@", "").replace("@R@", "/"), "/")
    (OUT / ".nojekyll").write_text("")

    # ---- robots, sitemap, llms.txt
    urls = ["", "en/", "work.html", "en/work.html", "faq.html", "en/faq.html", "blog/"] + [f"blog/{p['slug']}.html" for p in POSTS]
    pri = {"": "1.0", "en/": "0.8"}
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{TODAY}</lastmod><priority>{pri.get(u,'0.7')}</priority></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    (OUT / "llms.txt").write_text(f"""# 搵到你 FindU
> Hong Kong website design for tradesmen, contractors and small shops. Cantonese and English. WhatsApp +852 6142 7288.

- Plans (launch offer, one-off): one-page site HK$3,000 (usually HK$3,800); multi-page site HK$4,800 (usually HK$6,800). Hosting and upkeep HK$800 a year; domain paid by the customer at cost. Monthly care (website updates plus social media) HK$980 a month.
- Every site: mobile-first, one-tap WhatsApp, Google Business Profile set-up, Google map, separate Chinese and English versions.
- Case study: LE-RELAX's new site received 163 WhatsApp enquiries in 4 weeks (mid-Nov to 9 Dec 2026).

## Pages
- [Home (中文)]({SITE}/)
- [Home (English)]({SITE}/en/)
- [Our work]({SITE}/en/work.html)
- [FAQ]({SITE}/en/faq.html)
- [Articles (Chinese)]({SITE}/blog/)
""")

USED_IMG = {"icon.svg", "apple-touch-icon.png", "og.jpg", "lr-desktop.webp", "lr-mobile.webp", *[f"{k}-s{i}{t}.webp" for k in ("lr","hk") for i in range(1,6) for t in ("","-t")],
            "shower-configurator.mp4", "shower-poster.jpg", "promo-montage.mp4", "promo-poster.jpg", "game-typhoon.mp4", "game-poster.jpg",
            "sh-black-double-800.webp", "w19-casement-bedroom-800.webp"}

if __name__ == "__main__":
    build(); print("built", sum(1 for _ in OUT.rglob("*.html")), "pages")
