#!/usr/bin/env python3
"""Labeled heroes for the 10-part BIND 9 CVE-2026-19630 / 19667 disclosure."""
import os
import math
from PIL import Image, ImageDraw, ImageFont

DIR = "/mnt/d/k/internetworking/owlman/BIND9/images"
os.makedirs(DIR, exist_ok=True)
W, H = 1200, 675
BG = (13, 15, 20); PANEL = (24, 28, 40); PANEL2 = (32, 37, 54); GRID = (28, 33, 47)
BLUE = (96, 165, 250); CYAN = (80, 200, 230); RED = (240, 72, 62)
AMBER = (245, 184, 61); GREEN = (74, 222, 128); VIOLET = (139, 124, 246)
WHITE = (240, 242, 248); GREY = (150, 158, 178); DARKGREY = (100, 108, 130)
FDIR = "/usr/share/fonts/truetype/dejavu/"


def F(s, b=True):
    p = FDIR + ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf")
    if not os.path.exists(p):
        p = FDIR + "DejaVuSans.ttf"
    return ImageFont.truetype(p, s)


def new():
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.rectangle([0, 0, W, 10], fill=(20, 22, 30)); d.rectangle([0, H - 10, W, H], fill=(20, 22, 30))
    return img, d


def wrap(d, t, f, mw):
    out, cur = [], ""
    for w in t.split():
        x = (cur + " " + w).strip()
        if d.textlength(x, font=f) <= mw: cur = x
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out


def fit(d, t, mw, size, b=True, minsize=10):
    s = size
    while s > minsize and d.textlength(t, font=F(s, b)) > mw:
        s -= 1
    return F(s, b)


def header(d, t, s, c=BLUE):
    y = 24; f = F(32)
    for ln in wrap(d, t, f, 1080):
        d.text((60, y), ln, font=f, fill=c); y += 38
    d.text((60, y + 2), s, font=F(16, False), fill=GREY)
    return y + 28


def panel(d, x, y, w, h, fill=PANEL, outline=(52, 60, 84), width=2, radius=14):
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=outline, width=width)


def center(d, cx, y, t, s, c, b=True):
    f = F(s, b); d.text((cx - d.textlength(t, font=f) / 2, y), t, font=f, fill=c)


def arrow(d, x1, y1, x2, y2, col=BLUE, w=3, size=10):
    d.line([(x1, y1), (x2, y2)], fill=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - size * math.cos(a - math.pi / 6), y2 - size * math.sin(a - math.pi / 6))
    p2 = (x2 - size * math.cos(a + math.pi / 6), y2 - size * math.sin(a + math.pi / 6))
    d.polygon([p1, (x2, y2), p2], fill=col)


def box(d, x, y, w, h, t, s=None, c=BLUE, ts=18, ss=13):
    panel(d, x, y, w, h, outline=c, width=2)
    d.text((x + 14, y + 10), t, font=fit(d, t, w - 28, ts), fill=c)
    if s:
        yy = y + 10 + ts + 6
        for ln in wrap(d, s, F(ss, False), w - 28):
            d.text((x + 14, yy), ln, font=F(ss, False), fill=GREY); yy += ss + 5


def save(img, n): img.save(os.path.join(DIR, n), quality=92)


# ---------------------------------------------------------------- cover
img, d = new()
d.text((68, 118), "BIND 9", font=F(64), fill=BLUE)
d.text((68, 200), "Two ways to stop the resolver", font=F(40), fill=WHITE)
d.text((68, 262), "CVE-2026-19630  ·  CVE-2026-19667", font=F(22), fill=AMBER)
d.text((68, 300), "Ten parts: the installed base, the parser, the 65,536-byte truncation,",
       font=F(17, False), fill=GREY)
d.text((68, 324), "the 9.18 end-of-life trap, and the verified upstream fixes.",
       font=F(17, False), fill=GREY)
for i in range(10):
    x = 68 + i * 50
    d.rounded_rectangle([x, 402, x + 36, 410], radius=4, fill=RED if i in (6,) else BLUE)
d.text((68, 432), "Impact 7.09 · rank 7 of 26 · C=3 · uncovered 0.00 · AVAIL", font=F(16, False), fill=AMBER)
# right-hand graphic: pointer chain collapsing to zero
panel(d, 760, 110, 380, 360)
for i in range(5):
    x = 790 + i * 62
    d.rounded_rectangle([x, 160, x + 48, 220], radius=6, outline=BLUE if i < 4 else RED, width=3, fill=PANEL2)
    d.text((x + 16, 180), "ptr", font=F(14), fill=GREY)
    if i < 4: arrow(d, x + 50, 190, x + 60, 190, col=GREY, w=2, size=6)
for i in range(4):
    d.line([(790 + i * 62 + 24, 224), (820 + i * 62, 286)], fill=GREY, width=2)
d.rounded_rectangle([820, 292, 1080, 360], radius=8, outline=RED, width=4, fill=(40, 22, 26))
d.text((840, 306), "65536 → 0", font=F(26), fill=RED)
d.text((840, 340), "16-bit length truncation", font=F(13, False), fill=GREY)
d.text((68, 520), "The fix is upstream's, not ours. The 9.18 branch never gets it.",
       font=F(16, False), fill=WHITE)
save(img, "cover-banner.jpg")

# ---------------------------------------------------------------- p1
img, d = new()
header(d, "The resolver under everything",
       "BIND 9 answers the query every other service makes first")
# hierarchy
panel(d, 60, 140, 500, 400)
d.rounded_rectangle([230, 162, 390, 208], radius=8, outline=VIOLET, width=3, fill=PANEL2)
center(d, 310, 174, "root", 16, VIOLET)
for i, t in enumerate(["com", "net", "org"]):
    x = 120 + i * 150
    d.rounded_rectangle([x, 250, x + 110, 292], radius=6, outline=CYAN, width=2, fill=PANEL2)
    center(d, x + 55, 262, t, 14, CYAN)
    arrow(d, 310, 210, x + 55, 246, col=GREY, w=2, size=6)
for i, t in enumerate(["ns1", "ns2", "ns3"]):
    x = 120 + i * 150
    d.rounded_rectangle([x, 338, x + 110, 380], radius=6, outline=BLUE, width=2, fill=PANEL2)
    center(d, x + 55, 350, t, 14, BLUE)
    arrow(d, x + 55, 294, x + 55, 334, col=GREY, w=2, size=6)
d.rounded_rectangle([190, 438, 430, 492], radius=8, outline=AMBER, width=3, fill=PANEL2)
center(d, 310, 452, "resolver / cache", 15, AMBER)
for i in range(3):
    arrow(d, 230 + i * 70, 494, 230 + i * 70, 518, col=AMBER, w=2, size=6)
d.text((120, 520), "clients ask one name, wait for one answer", font=F(12, False), fill=GREY)
# cards
for i, (t, s, c) in enumerate([
        ("Authoritative", "owns zones, answers from data", CYAN),
        ("Recursive", "walks root → TLD → authority", BLUE),
        ("One parser", "every message, every feature", RED)]):
    box(d, 610, 158 + i * 128, 530, 106, t, s, c, ts=20, ss=14)
d.text((60, 570), "When the parser stops, every dependent service stops with it.",
       font=F(16), fill=WHITE)
save(img, "part1-hero.jpg")

# ---------------------------------------------------------------- p2
img, d = new()
header(d, "Sixty-five percent of the Internet",
       "The installed base is large, old, and mostly invisible")
# donut
panel(d, 60, 140, 420, 400)
cx, cy, r = 270, 330, 110
d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=(45, 52, 72), width=26)
d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 234, fill=BLUE, width=26)
center(d, cx, cy - 24, "65%", 40, WHITE)
center(d, cx, cy + 26, "of Internet name servers", 12, GREY, False)
center(d, cx, cy + 48, "Infoblox survey", 11, DARKGREY, False)
d.text((100, 470), "ISC claims >80% of the DNS software market.", font=F(13, False), fill=GREY)
# bars
panel(d, 510, 140, 630, 400)
rows = [("Infoblox name-server share", 0.65, 65, BLUE),
        ("ISC software-market claim", 0.80, 80, CYAN)]
for i, (t, frac, val, c) in enumerate(rows):
    y = 180 + i * 78
    d.text((534, y), t, font=F(14, False), fill=WHITE)
    d.rounded_rectangle([534, y + 24, 1096, y + 46], radius=6, fill=(45, 52, 72))
    d.rounded_rectangle([534, y + 24, 534 + int(562 * frac), y + 46], radius=6, fill=c)
    d.text((1050, y + 26), f"{val}%", font=F(13), fill=WHITE)
for i, t in enumerate(["ISPs and hosting", "enterprises", "TLD and root operators",
                       "appliances and images"]):
    d.text((534, 344 + i * 34), "·  " + t, font=F(15, False), fill=GREY)
d.text((60, 570), "Share is concentration risk: one parser bug is everyone's outage.",
       font=F(16), fill=AMBER)
save(img, "part2-userbase.jpg")

# ---------------------------------------------------------------- p3
img, d = new()
header(d, "Every service fails at once",
       "One daemon, six jobs, one shared message path")
cards = [
    ("Authoritative", "zones, delegations, wildcards", "SOA, NS, glue, DNAME, DNSSEC", CYAN),
    ("Recursive", "root walk, QNAME minimisation", "cache by TTL, DNSSEC validation", BLUE),
    ("DNSSEC", "signing and validation", "RRSIG, DNSKEY, DS, NSEC/NSEC3", VIOLET),
    ("Transfers", "AXFR / IXFR, often over TCP", "TSIG-authenticated zone movement", GREEN),
    ("Dynamic update", "DHCP and directory writes", "UPDATE messages, every field parsed", AMBER),
    ("Views + RPZ", "policy in the resolution path", "split horizon, answer overrides", RED),
]
for i, (t, s, det, c) in enumerate(cards):
    x = 60 + (i % 3) * 370; y = 150 + (i // 3) * 180
    box(d, x, y, 340, 150, t, s, c, ts=19, ss=13)
    d.text((x + 14, y + 94), det, font=F(11, False), fill=GREY)
d.text((60, 540), "A bug in the shared parser is a bug in every one of them.",
       font=F(17), fill=WHITE)
d.text((60, 574), "No special feature has to be enabled; every query walks the path.",
       font=F(13, False), fill=GREY)
save(img, "part3-uses.jpg")

# ---------------------------------------------------------------- p4
img, d = new()
header(d, "The memory-safety tax",
       "BIND against Knot, NSD, PowerDNS, Unbound and vendor DNS")
rows = [
    ("BIND 9", "one daemon: auth + recursion + RPZ", "largest C parser surface", BLUE),
    ("Knot DNS", "fast authoritative, small footprint", "authoritative only", GREEN),
    ("NSD", "conservative, minimal, predictable", "no recursion, fewer features", CYAN),
    ("PowerDNS", "SQL/LDAP backends, split roles", "more moving parts", VIOLET),
    ("Unbound", "small recursive resolver, DNSSEC", "no authoritative service", AMBER),
    ("Vendor DNS", "support, UI, integration", "cost, closed, vendor latency", RED),
]
for i, (p, w, l, c) in enumerate(rows):
    y = 140 + i * 72
    panel(d, 60, y, 1080, 62)
    d.text((78, y + 10), p, font=fit(d, p, 190, 18), fill=c)
    d.text((280, y + 10), "wins: " + w, font=fit(d, "wins: " + w, 410, 13, False), fill=WHITE)
    d.text((280, y + 34), "trades: " + l, font=fit(d, "trades: " + l, 410, 12, False), fill=GREY)
d.text((60, 588), "Smaller is not invulnerable; it is a smaller target for the role it plays.",
       font=F(15), fill=AMBER)
save(img, "part4-alternatives.jpg")

# ---------------------------------------------------------------- p5
img, d = new()
header(d, "Inside the message parser",
       "Counted sections, backward pointers, 16-bit lengths")
# wire message
panel(d, 60, 140, 540, 400)
d.text((80, 156), "wire message", font=F(16), fill=CYAN)
hdr = [("ID", 60), ("flags", 70), ("QD", 42), ("AN", 42), ("NS", 42), ("AR", 42)]
x = 84
for t, w in hdr:
    d.rounded_rectangle([x, 190, x + w, 224], radius=4, outline=GREY, width=2, fill=PANEL2)
    center(d, x + w / 2, 198, t, 12, WHITE)
    x += w + 10
for i in range(3):
    y = 254 + i * 54
    d.rounded_rectangle([84, y, 360, y + 40], radius=5, outline=BLUE, width=2, fill=PANEL2)
    d.text((96, y + 10), ["question", "answer", "authority"][i], font=F(13), fill=BLUE)
    d.rounded_rectangle([372, y, 560, y + 40], radius=5, outline=GREY, width=2, fill=PANEL2)
    d.text((384, y + 10), "name + type + class", font=F(11, False), fill=GREY)
d.text((84, 430), "0xC0 | 14-bit offset → earlier name", font=F(14), fill=AMBER)
# pointer chain
panel(d, 630, 140, 510, 400)
d.text((650, 156), "pointer chain", font=F(16), fill=CYAN)
for i in range(4):
    y = 190 + i * 70
    d.rounded_rectangle([660, y, 780, y + 50], radius=6, outline=BLUE if i < 3 else RED, width=3, fill=PANEL2)
    d.text((674, y + 14), f"name {i + 1}", font=F(12), fill=WHITE)
    d.text((830, y + 14), "→ pointer", font=F(12, False), fill=GREY)
    if i < 3: arrow(d, 786, y + 25, 820, y + 25 + 45, col=GREY, w=2, size=6)
d.rounded_rectangle([660, 470, 1080, 516], radius=6, outline=RED, width=3, fill=(40, 22, 26))
d.text((676, 482), "budget: 4 follows per message byte", font=F(14), fill=RED)
d.text((60, 570), "A pointer adds no bytes; a chain adds unbounded work.",
       font=F(16), fill=WHITE)
save(img, "part5-parser.jpg")

# ---------------------------------------------------------------- p6
img, d = new()
header(d, "The smaller failures",
       "The 2026 batch: one parser, many edge cases")
cves = [("CVE-2026-19662", "cache proof use-after-free", RED),
        ("CVE-2026-19666", "DNS64 assertion failure", AMBER),
        ("CVE-2026-19668", "DNSSEC validation CPU burn", AMBER),
        ("CVE-2026-75029", "repeated SOA/CNAME/DNAME", RED),
        ("CVE-2026-81736", "SVCB/HTTPS alias CPU burn", AMBER),
        ("CVE-2026-94300", "GSS-TSIG memory corruption", RED),
        ("CVE-2026-96888", "redirect + strict QNAME", AMBER),
        ("CVE-2026-97313", "RPZ resume bug", AMBER)]
for i, (c, s, col) in enumerate(cves):
    x = 60 + (i % 2) * 550
    y = 140 + (i // 2) * 78
    panel(d, x, y, 520, 64, outline=col, width=2)
    d.text((x + 14, y + 8), c, font=F(14), fill=col)
    d.text((x + 14, y + 32), s, font=F(12, False), fill=GREY)
d.text((60, 476), "9.20.30 alone carries 19630, 94300, 96888 and 97313.",
       font=F(15), fill=WHITE)
d.text((60, 508), "9.20.29 carries 19667 plus the DNSSEC/cache batch.",
       font=F(15), fill=WHITE)
d.text((60, 566), "Backporting one CVE is how a fleet stays half-patched.",
       font=F(16), fill=AMBER)
save(img, "part6-edges.jpg")

# ---------------------------------------------------------------- p7
img, d = new()
header(d, "The first and most fundamental flaw",
       "65,536 bytes of negative cache record become zero")
panel(d, 60, 140, 620, 400)
d.text((80, 156), "dns_ncache_add(): unsigned char data[65536]", font=F(14), fill=CYAN)
# buffer grid
for i in range(16):
    x = 82 + (i % 8) * 72
    y = 194 + (i // 8) * 44
    d.rectangle([x, y, x + 62, y + 34], outline=GREY, width=2, fill=PANEL2)
d.rectangle([82 + 7 * 72, 238, 82 + 7 * 72 + 62, 272], outline=RED, width=4, fill=(40, 22, 26))
d.text((82, 300), "record fills the buffer: 65536 bytes", font=F(13, False), fill=WHITE)
d.text((82, 330), "16-bit store: 65536 mod 65536 = 0", font=F(17), fill=RED)
d.text((82, 366), "cache entry: length = 0", font=F(15), fill=AMBER)
d.text((82, 398), "reader trusts length, walks zero bytes, asserts", font=F(13, False), fill=GREY)
d.text((82, 430), "named aborts; every client loses resolution", font=F(14), fill=WHITE)
# right: two fixes
box(d, 710, 148, 430, 118, "19667: range check", "reject r.length > DNS_RDATA_MAXLENGTH; buffer now UINT16_MAX", GREEN, ts=19, ss=13)
box(d, 710, 286, 430, 118, "19630: work budget", "4 pointer follows per message byte; FORMERR when exhausted", AMBER, ts=19, ss=13)
box(d, 710, 424, 430, 100, "Both upstream", "9.20.30 / 9.21.27, and 9.21.26 for 19667", BLUE, ts=19, ss=13)
d.text((60, 570), "CWE-197 and CWE-407 · CVSS 7.5 · remote, no credentials",
       font=F(15), fill=GREY)
save(img, "part7-truncation.jpg")

# ---------------------------------------------------------------- p8
img, d = new()
header(d, "The patch that isn't in your branch",
       "9.18.50 is the last vulnerable release, not the fix")
# branch lines
branches = [
    ("9.21", "9.21.25", "9.21.26", "9.21.27", GREEN, "current"),
    ("9.20", "9.20.27", "9.20.29", "9.20.30", GREEN, "stable"),
    ("9.18", "9.18.50", "EOL", "no fix", RED, "end of life"),
]
for i, (b, pre, fix1, fix2, col, note) in enumerate(branches):
    y = 150 + i * 140
    d.text((70, y), b, font=F(24), fill=col)
    d.text((70, y + 34), note, font=F(11, False), fill=GREY)
    d.line([(170, y + 18), (1080, y + 18)], fill=(60, 68, 92), width=4)
    for j, (t, c) in enumerate([(pre, GREY), (fix1, col), (fix2, col)]):
        x = 300 + j * 250
        d.ellipse([x - 9, y + 9, x + 9, y + 27], fill=c)
        d.text((x - 40, y + 40), t, font=F(13, False), fill=WHITE if c != GREY else GREY)
        if j < 2: arrow(d, x + 14, y + 18, x + 236, y + 18, col=(60, 68, 92), w=2, size=6)
d.text((60, 570), "Fixed: 9.20.30 and 9.21.27. Current: 9.20.31 and 9.21.28.",
       font=F(15), fill=WHITE)
d.text((60, 600), "9.18 has no 9.18.51; migrating is the only fix.", font=F(14), fill=AMBER)
save(img, "part8-versions.jpg")

# ---------------------------------------------------------------- p9
img, d = new()
header(d, "From one query to a dead resolver",
       "The 19667 chain: a domain, a query, a zero-length entry")
steps = ["attacker domain", "authoritative answer", "resolver queries",
         "ncache truncates", "zero-length entry", "read + assert", "named dies"]
for i, t in enumerate(steps):
    x = 60 + i * 158
    c = RED if i >= 3 else BLUE
    panel(d, x, 160, 140, 96, outline=c, width=2)
    for j, ln in enumerate(wrap(d, t, F(12, False), 112)):
        d.text((x + 14, 186 + j * 17), ln, font=F(12, False), fill=WHITE)
    if i < 6: arrow(d, x + 144, 208, x + 154, 208, col=GREY, w=2, size=5)
# second chain
d.text((60, 288), "19630: amplification instead of truncation", font=F(15), fill=CYAN)
steps2 = ["botnet packets", "pointer chains", "worker threads", "queue grows",
          "queries time out", "estate degrades"]
for i, t in enumerate(steps2):
    x = 60 + i * 182
    c = AMBER if i >= 2 else BLUE
    panel(d, x, 322, 164, 86, outline=c, width=2)
    for j, ln in enumerate(wrap(d, t, F(12, False), 136)):
        d.text((x + 14, 346 + j * 17), ln, font=F(12, False), fill=WHITE)
    if i < 5: arrow(d, x + 168, 365, x + 178, 365, col=GREY, w=2, size=5)
panel(d, 60, 440, 1080, 100)
d.text((80, 458), "No credentials. No zone access. Ordinary DNS traffic.",
       font=F(18), fill=WHITE)
d.text((80, 492), "The resolver's job is to talk to strangers; that is the attack surface.",
       font=F(14, False), fill=GREY)
d.text((60, 578), "One restart looks random; repetition is the campaign.", font=F(15), fill=AMBER)
save(img, "part9-chain.jpg")

# ---------------------------------------------------------------- p10
img, d = new()
header(d, "The way out: patch, rate-limit, restrict",
       "Fixed releases, resolver controls, and a short upgrade path")
rungs = [
    ("1", "Upgrade the branch", "9.20.30+ / 9.21.27+; migrate 9.18", GREEN),
    ("2", "Rate-limit", "RRL caps work per client and query shape", AMBER),
    ("3", "Restrict recursion", "allow-recursion / allow-query-cache", BLUE),
    ("4", "Reduce consequences", "minimal-responses · RPZ · views", VIOLET),
    ("5", "Monitor", "QPS gap · CPU · restarts · cache anomalies", CYAN),
]
for i, (n, t, s, c) in enumerate(rungs):
    y = 145 + i * 82
    panel(d, 60, y, 720, 70, outline=c, width=2)
    d.text((78, y + 16), n, font=F(22), fill=c)
    d.text((118, y + 12), t, font=F(17), fill=WHITE)
    d.text((118, y + 38), s, font=F(12, False), fill=GREY)
# shield
d.polygon([(960, 170), (1070, 208), (1070, 330), (960, 396), (850, 330), (850, 208)],
          fill=PANEL2, outline=GREEN, width=5)
d.line([(915, 262), (950, 304), (1010, 220)], fill=GREEN, width=8)
d.text((850, 430), "upstream fix verified", font=F(14), fill=GREEN)
d.text((60, 570), "The release is the remediation. The diff is the proof.",
       font=F(16), fill=WHITE)
save(img, "part10-fix.jpg")
print("wrote", len([f for f in os.listdir(DIR) if f.endswith('.jpg')]), "heroes")