"""Bag price comparison page (/compare/), built from prices/bags.json.

build.py calls page(). All prices live in the JSON file; nothing here needs editing
when a price changes. A missing link, condition or date stops the build, so a price
without a source can't be published by accident.
"""
import datetime
import html
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices", "bags.json")

# Our own simple outlines. Shop photos are not used: no permission has been given.
DRAWINGS = {
    "bucket": '<path d="M30 48 24 98h72l-6-50"/><path d="M30 48c8-8 52-8 60 0-8 7-52 7-60 0Z"/><path d="M34 46C38 8 82 8 86 46M25 88h70M52 52l-4 18M68 52l4 18"/>',
    "speedy": '<path d="M22 58c0-9 6-12 14-12h48c8 0 14 3 14 12l4 32c0 6-4 8-9 8H27c-5 0-9-2-9-8Z"/><path d="M44 54V38c0-20 32-20 32 0v16M28 46h64"/>',
    "keepall": '<path d="M10 60c0-10 7-14 16-14h68c9 0 16 4 16 14v26c0 8-5 12-12 12H22c-7 0-12-4-12-12Z"/><path d="M40 98V40c0-20 40-20 40 0v58M46 98V46M74 98V46"/>',
    "alma": '<path d="M18 98c0-34 8-54 42-54s42 20 42 54Z"/><path d="M44 58V36c0-18 32-18 32 0v22M19 88h82"/>',
    "pochette": '<path d="M20 60h80v28c0 6-4 10-10 10H30c-6 0-10-4-10-10Z"/><path d="M24 60C34 6 86 6 96 60M20 68h80"/>',
    "papillon": '<rect x="16" y="58" width="88" height="40" rx="17"/><path d="M36 98V52c0-44 48-44 48 0v46M42 98V54M78 98V54"/>',
    "metis": '<path d="M22 50h76v42c0 4-2 6-6 6H28c-4 0-6-2-6-6Z"/><path d="M22 50c0 24 10 30 38 30s38-6 38-30M46 50V38c0-10 28-10 28 0v12"/><circle cx="60" cy="80" r="5"/>',
    "flap": '<path d="M18 50h84v42c0 4-2 6-6 6H24c-4 0-6-2-6-6Z"/><path d="M18 50v26c0 3 2 5 5 5h74c3 0 5-2 5-5V50M30 50C36 4 84 4 90 50"/><circle cx="60" cy="81" r="5"/>',
}

CSS = """
.intro{margin:40px 0 0;max-width:680px}
.intro p{margin:14px 0 0;font-size:19px}
.picks{list-style:none;margin:36px 0 0;padding:0;display:grid;grid-template-columns:repeat(5,1fr);border-top:1px solid var(--rule);border-left:1px solid var(--rule)}
.picks li{border-right:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.picks a{display:block;height:100%;padding:18px 16px;text-decoration:none}
.picks a:hover,.picks a:focus-visible{background:var(--tint)}
.picks svg{display:block;width:84px;margin:0 auto 12px}
.picks b{display:block;font-weight:500;line-height:1.2}
.picks span{display:block;font-size:16px;color:var(--muted)}
.drawing{fill:none;stroke:var(--ink);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.bag{display:grid;grid-template-columns:240px minmax(0,1fr);gap:0 56px;margin-top:64px;padding-top:28px;border-top:1px solid var(--ink);scroll-margin-top:8px}
.bag .drawing{width:170px;display:block}
.bag h2{margin:0;line-height:1.1}
.bag .sub{font-size:17px}
.offers{list-style:none;margin:0;padding:0}
.offers li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 20px;padding:14px 0;border-bottom:1px solid var(--rule)}
.offers li:first-child{padding-top:0}
.offers p{margin:0;font-size:16px;color:var(--muted);line-height:1.4}
.offers .shop{font-size:19px;color:var(--ink)}
.offers .shop small{font-size:16px;color:var(--muted)}
.offers .shop a{display:inline-block;padding:4px 0}
.offers .cost{text-align:right}
.offers .price{font-size:23px;color:var(--ink);white-space:nowrap;line-height:1.35}
.tag{display:inline-block;border:1px solid var(--ink);color:var(--ink);font-size:14px;line-height:1.2;padding:2px 7px;vertical-align:2px}
.tag.own{background:var(--ink);color:#fff}
.gaps{margin:12px 0 0;padding:0;list-style:none;font-size:16px;color:var(--muted)}
.how{max-width:680px}
.how p,.how li{font-size:17px}
.how ul{padding-left:20px;margin:0}
.how li{margin-bottom:6px}
.how h3{font-size:19px;font-weight:500;margin:28px 0 6px}
@media (max-width:900px){.picks{grid-template-columns:repeat(3,1fr)}}
@media (max-width:640px){
  .intro{margin-top:28px}
  .picks{grid-template-columns:repeat(2,1fr);margin-top:28px}
  .picks a{padding:14px 12px}
  .bag{display:block;margin-top:44px;padding-top:22px}
  .bag header{display:flex;gap:16px;align-items:center;margin-bottom:18px}
  .bag .drawing{width:84px;flex:none}
  .offers li{gap:2px 14px}
  .offers .cost{max-width:136px}
}
"""

e = html.escape


def kr(n):
    return f"{round(n):,}\u00a0kr."


def pct(x):
    return f"{x * 100:g}%"


def date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


def final_price(offer, shop, model, data):
    """The one price shown, in kroner: item, plus delivery where the shop states it, plus import for Japan."""
    rate = data["rates"]["dkk_per_100"][shop["currency"]] / 100
    if not shop.get("estimate"):
        return (offer["price"] + (shop["delivery"] or 0)) * rate
    j = data["japan"]
    yen = offer["price"] + j["domestic_delivery_jpy"] + j["buying_service_jpy"] + j["shipping_jpy"][model["parcel"]]
    if offer["price"] > j["export_clearance_over_jpy"]:
        yen += j["export_clearance_jpy"]
    return yen * rate * (1 + j["duty"][model["material"]]) * (1 + j["vat"]) + j["import_fee_dkk"]


def load():
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    shops = {s["id"]: s for s in data["shops"]}
    for m in data["models"]:
        for o in m["offers"]:
            where = f"{m['id']} / {o.get('shop')}"
            if o.get("shop") not in shops:
                raise ValueError(f"prices/bags.json: unknown shop in {where}")
            for field in ("price", "url", "condition", "seen"):
                if not o.get(field):
                    raise ValueError(f"prices/bags.json: '{field}' is missing in {where}")
            if not o["url"].startswith("https://"):
                raise ValueError(f"prices/bags.json: the link must start with https:// in {where}")
            datetime.date.fromisoformat(o["seen"])
            o["final"] = final_price(o, shops[o["shop"]], m, data)
        listed = {o["shop"] for o in m["offers"]}
        for s in {i for i, s in shops.items() if not s.get("own")} - listed - set(m["gaps"]):
            m["gaps"][s] = "No price found"
        m["offers"].sort(key=lambda o: o["final"])
    return data, shops


def drawing(name):
    return f'<svg class="drawing" viewBox="0 0 120 108" aria-hidden="true">{DRAWINGS[name]}</svg>'


def offer_row(o, shop):
    est = shop.get("estimate")
    tags = '<span class="tag own">PusherLux’s own bag</span> ' if shop.get("own") else ""
    tags += '<span class="tag">Estimate</span> ' if est else ""
    under = f"{o['price']:,} yen in the shop" if est else shop["delivery_note"]
    note = f"<p>{e(o['note'])}</p>" if o.get("note") else ""
    return f"""<li><div><p class="shop"><a href="{e(o['url'])}" rel="noopener">{e(shop['name'])}</a> <small>{e(shop['country'])}</small> {tags}</p>
<p>Condition: {e(o['condition'])}</p>{note}<p>Seen {date(o['seen'])}</p></div>
<div class="cost"><p class="price">{'about ' if est else ''}{kr(o['final'])}</p><p>{e(under)}</p></div></li>"""


def bag_section(m, shops):
    rows = "\n".join(offer_row(o, shops[o["shop"]]) for o in m["offers"])
    gaps = "".join(f"<li>{e(s['name'])}: {e(m['gaps'][i])}</li>" for i, s in shops.items() if i in m["gaps"])
    gaps = f'<ul class="gaps">{gaps}</ul>' if gaps else ""
    return f"""<section class="bag" id="{e(m['id'])}">
<header>{drawing(m['drawing'])}<div><p class="kicker" style="margin:0">{e(m['brand'])}</p><h2>{e(m['name'])}</h2><p class="sub">{e(m['variant'])}</p></div></header>
<div><ul class="offers">
{rows}
</ul>{gaps}</div></section>"""


def pick(m, shops):
    lines = []
    for est, text in ((False, "From {}"), (True, "Japan about {}")):
        prices = [o["final"] for o in m["offers"] if bool(shops[o["shop"]].get("estimate")) == est]
        if prices:
            lines.append(f"<span>{text.format(kr(min(prices)))}</span>")
    low = "".join(lines) or "<span>No price found</span>"
    return f'<li><a href="#{e(m["id"])}">{drawing(m["drawing"])}<b>{e(m["brand"])} {e(m["name"])}</b>{low}</a></li>'


def page(asset_root, site, shop_name, email, base_css, logo):
    data, shops = load()
    models, j, rates = data["models"], data["japan"], data["rates"]
    own = any(shops[o["shop"]].get("own") for m in models for o in m["offers"])
    nordic = sum(1 for s in shops.values() if not s.get("estimate") and not s.get("own"))
    own_line = ("Its own bags are marked “PusherLux’s own bag”." if own
                else "None of the bags on this page are its own. If one is added, it will be clearly marked.")
    sources = ", ".join(f'<a href="{e(s["url"])}">{e(s["label"])}</a>' for s in j["sources"])
    per100 = rates["dkk_per_100"]
    title = "What the same bag costs, shop by shop"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bag prices compared · {shop_name}</title>
<meta name="description" content="Secondhand designer bags compared across Scandinavian shops and Japan, with one final price in kroner.">
<meta name="robots" content="noindex">
<link rel="canonical" href="{site}/compare/"><link rel="icon" href="{asset_root}favicon.png">
<style>{base_css}{CSS}</style></head>
<body><div class="wrap">
<header class="top"><a class="logo" href="/" aria-label="{shop_name}">{logo}</a><span class="kicker">Bag prices</span></header>
<main>
<div class="intro"><h1>{title}</h1>
<p>{len(models)} secondhand bags, {nordic} Scandinavian shops and Japan. One final price in Danish kroner, cheapest first.</p></div>
<ul class="picks">
{chr(10).join(pick(m, shops) for m in models)}
</ul>
{chr(10).join(bag_section(m, shops) for m in models)}
<section class="block how" id="how"><h2>How the prices work</h2>
<ul>
<li>Each price is the lowest one found for that model in good or better condition, or the shop’s closest wording. The bags are used and differ, so read the condition too.</li>
<li>Every price was seen on the date shown. Each bag is usually the only one, so it may be sold or repriced since. The shop’s own page always decides.</li>
<li>Where a shop doesn’t state its delivery cost, it is not in the price, and the row says so.</li>
<li>At Magasin only the newest pages of each category were checked, so it may have cheaper ones.</li>
<li>Prices in other currencies use the rates of {date(rates['date'])}: 100 SEK = {per100['SEK']:.2f} kr., 100 yen = {per100['JPY']:.2f} kr. (<a href="{e(rates['source'])}">source</a>).</li>
</ul>
<h3>Japan is an estimate</h3>
<p>Trefac does not ship abroad, so you need a buying service that forwards the bag. The estimate adds {j['domestic_delivery_jpy']} yen delivery inside Japan, {j['buying_service_jpy']:,} yen for the buying service, {j['shipping_jpy']['small']:,} yen EMS shipping ({j['shipping_jpy']['large']:,} yen for large bags), {j['export_clearance_jpy']:,} yen export clearance for bags over {j['export_clearance_over_jpy']:,} yen, the most likely duty ({pct(j['duty']['canvas'])} for coated canvas, {pct(j['duty']['leather'])} for leather), {pct(j['vat'])} VAT and a {j['import_fee_dkk']} kr. import fee. Card exchange fees are not included. Customs decides the final amount.</p>
<p>Sources: {sources}.</p>
<h3>Who makes this page</h3>
<p>{shop_name}, which also sells secondhand designer bags. {own_line} {shop_name} is not affiliated with the brands named here.</p>
</section>
</main>
<footer class="bottom"><span>Last updated {date(data['updated'])}</span><a href="mailto:{email}">{email}</a></footer>
</div></body></html>
"""
