#!/usr/bin/env python3
"""Build the mongosh ingest payload for the BIND 9 CVE-2026-19630/19667 series."""
import json
import re
import os

import markdown

SRC = "/mnt/d/k/internetworking/owlman/BIND9"
PRODUCT = "bind9"
TOPIC_ID = "6b05f6dcdb3012c767d50e70"   # core-infrastructure
USER_ID = "20662f7bd5163d58b8a8cc15"

FIG1 = ('<figure class="article-fig" style="margin-top:1rem">'
        '<img src="https://owlman.info/assets/img/%s/%s" alt=""></figure>')
FIG2 = ('<figure class="article-fig">'
        '<img src="/assets/img/%s/v1/%s" alt="" loading="lazy"></figure>')

HERO = {
    1: "part1-hero.jpg", 2: "part2-userbase.jpg", 3: "part3-uses.jpg",
    4: "part4-alternatives.jpg", 5: "part5-parser.jpg", 6: "part6-edges.jpg",
    7: "part7-truncation.jpg", 8: "part8-versions.jpg", 9: "part9-chain.jpg",
    10: "part10-fix.jpg",
}

HOMETEXT = {
    1: "BIND 9 answers the query every other service makes first. Ten parts on two 2026 availability bugs in its message parser: CVE-2026-19630 (unbounded compression work) and CVE-2026-19667 (65,536 bytes truncated to zero). Fixed upstream; the 9.18 branch never gets the fix.",
    2: "Roughly 65% of Internet name servers run BIND, and the installed base is old and invisible. Two populations — public authoritative operators with scrubbing, and internal resolvers with no edge to protect them — carry very different risk from the same parser.",
    3: "Authoritative service, recursion, DNSSEC, zone transfers, dynamic updates, views and RPZ all end in the same message parser. One daemon doing every job is BIND's advantage and the reason a single parser bug is an estate-wide availability event.",
    4: "BIND wins on breadth: authoritative and recursive service, views, RPZ, TSIG and DNSSEC in one binary. Knot, NSD, PowerDNS, Unbound and vendor DNS each win on a narrower role. The trade is the largest C parser surface in the field.",
    5: "A DNS message is a 12-byte header, four counted sections, backward compression pointers and 16-bit lengths. The negative cache builds records in a 64 KiB buffer and stores their length in 16 bits. That is where both bugs live.",
    6: "CVE-2026-19630 and 19667 arrived inside a 2026 cluster of BIND message-path bugs, from DNSSEC proof crashes to GSS-TSIG corruption. The release is the unit of patching; a single CVE cherry-pick leaves the rest of the batch missing.",
    7: "A negative cache record that fills a 64 KiB buffer exactly is stored as zero bytes, committed to the cache, and aborts named when read. The other bug is a parser with no work budget. CWE-197 and CWE-407, CVSS 7.5, both remotely reachable.",
    8: "The corpus says 9.18.50 is a fix. It is the final release of an end-of-life branch, published months before the advisories, and it is affected by both CVEs. The real fixed versions are 9.20.30 and 9.21.27 — and 9.21.26 for 19667 only.",
    9: "One chain needs a domain and a crafted negative answer; the other needs a botnet and small packets. Neither needs credentials. Both end with every client behind the resolver unable to resolve names, which means every dependent service fails at once.",
    10: "Upgrade to 9.20.30+ or 9.21.27+; 9.18 must migrate. Rate-limit the resolver, restrict recursion, trim responses, add RPZ, and watch the QPS-versus-completions gap. The download carries the real upstream patches, verified byte-for-byte.",
}


def build_story(part_no: int) -> dict:
    path = os.path.join(SRC, f"part-{part_no:02d}.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()

    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = dict(re.findall(r'^(\w+):\s*"?(.*?)"?\s*$', fm.group(1), re.M))
    body = text[fm.end():]

    body = re.sub(r"^# .*$\n", "", body, count=1, flags=re.M)
    body = re.sub(r"!\[[^\]]*\]\(images/[^)]+\)\n?", "", body, count=1)

    html = markdown.markdown(body, extensions=["tables", "fenced_code", "sane_lists", "nl2br"])

    fig1 = FIG1 % (PRODUCT, HERO[part_no])
    fig2 = FIG2 % (PRODUCT, f"part{part_no}.jpg")
    mnext = re.search(r"<p><strong>Next:", html)
    if mnext:
        html = html[:mnext.start()] + fig2 + "\n" + html[mnext.start():]
    else:
        html = html + "\n" + fig2

    bodytext = (fig1 + "\n" + html).strip()
    hometext = " ".join(HOMETEXT[part_no].split())

    print(f"part-{part_no:02d}: slug={meta['slug']} bodychars={len(bodytext)}")

    return {
        "title": meta["title"],
        "slug": meta["slug"],
        "hometext": hometext,
        "bodytext": bodytext,
        "status": "published",
        "comments_enabled": 1,
        "counter": 0,
        "rating_sum": 0,
        "rating_count": 0,
        "language": "en",
        "category_id": 413,
        "legacy_id": None,
        "author_name": "Site Admin",
    }


stories = [build_story(n) for n in range(1, 11)]

js = """const now = new Date();
const topic = ObjectId("%s");
const user = ObjectId("%s");
const stories = %s;
let inserted = 0, updated = 0;
for (const s of stories) {
  s.topic_id = topic; s.user_id = user; delete s._id;
  s.published_at = new Date(now); s.created_at = new Date(); s.updated_at = new Date();
  const r = db.stories.updateOne({slug: s.slug}, {$set: s}, {upsert: true});
  if (r.upsertedCount) inserted++; else if (r.modifiedCount) updated++;
}
print("inserted=" + inserted + " modified=" + updated);
""" % (TOPIC_ID, USER_ID, json.dumps(stories, indent=1))

out = "/home/sardius/.hermes/cache/scratch/bind9-ingest.js"
with open(out, "w", encoding="utf-8") as fh:
    fh.write(js)
print("Wrote", out, "(", len(js), "bytes )")