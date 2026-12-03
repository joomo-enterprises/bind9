# BIND 9 — CVE-2026-19630 / CVE-2026-19667: two ways to stop the resolver

Ten-part OwlMan disclosure series, with the real upstream patches.

- **Impact:** 7.09 — rank 7 of 26; product coverage C=3; uncovered 0.00;
  category AVAIL.
- **Defects:** CVE-2026-19630 — amplified resource exhaustion in inbound DNS
  message processing. Compression-pointer expansion with no work budget;
  CWE-407, CVSS 3.1 **7.5** (`AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H`).
  CVE-2026-19667 — 16-bit length truncation in `dns_ncache_add()`; a negative
  cache record that fills the 64 KiB buffer exactly is stored as zero bytes and
  aborts `named` when read. CWE-197, CVSS 3.1 **7.5**.
- **Fixed:** CVE-2026-19667 in **9.20.29 / 9.21.26** (16 September 2026);
  CVE-2026-19630 in **9.20.30 / 9.21.27** (21 October 2026).
- **Status correction:** the corpus labels both "fixed in 9.18.50 and 9.21.27".
  Both advisories list 9.18.50 as **affected**. 9.18 reached end of life in June
  2026; 9.18.50 (17 June 2026) is its final release and there is no 9.18.51.
  The series carries the correction and treats 9.18 as unfixed.
- **Verified 2026-12-04:** ISC advisories `cve-2026-19630` and `cve-2026-19667`,
  NVD records, the release directories, the upstream commits and the release
  changelogs.

Series prefix **`bind9-part-`**. Topic is `core-infrastructure`
(`6b05f6dcdb3012c767d50e70`); the only other story there is the php2shell
single article, so the download item carries the series prefix to avoid
cross-linking.

## The series

| Part | Headline | Slug |
|---|---|---|
| 1 | The resolver under everything | `bind9-part-01-the-resolver-under-everything` |
| 2 | Sixty-five percent of the Internet | `bind9-part-02-sixty-five-percent-of-the-internet` |
| 3 | Every service fails at once | `bind9-part-03-every-service-fails-at-once` |
| 4 | The memory-safety tax | `bind9-part-04-the-memory-safety-tax` |
| 5 | Inside the message parser | `bind9-part-05-inside-the-message-parser` |
| 6 | The smaller failures | `bind9-part-06-the-smaller-failures` |
| 7 | The first and most fundamental flaw: 65,536 bytes that become zero | `bind9-part-07-the-first-and-most-fundamental-flaw` |
| 8 | The patch that isn't in your branch | `bind9-part-08-the-patch-that-isnt-in-your-branch` |
| 9 | From one query to a dead resolver | `bind9-part-09-from-one-query-to-a-dead-resolver` |
| 10 | The way out: patch, rate-limit, restrict | `bind9-part-10-the-way-out` |

### Part 1 — The resolver under everything

DNS is the one service every other service calls first. BIND 9 is the software
most of the Internet uses to answer that call, and in 2026 two availability
bugs in its message parser turned ordinary traffic into a way to take it down.

### Part 2 — Sixty-five percent of the Internet

Roughly 65% of Internet name servers run BIND, and the installed base is old
and invisible. Public authoritative operators buy scrubbing; internal resolver
operators have no edge to protect them. Same software, different remediation.

### Part 3 — Every service fails at once

Authoritative service, recursion, DNSSEC, transfers, dynamic updates, views and
RPZ all end in the same parser. One daemon doing every job is the advantage and
the reason one parser bug is an estate-wide outage.

### Part 4 — The memory-safety tax

BIND wins on breadth; Knot, NSD, PowerDNS, Unbound and vendor DNS each win on a
narrower role. The price of breadth is the largest C parser surface in the
field.

### Part 5 — Inside the message parser

A 12-byte header, four counted sections, backward compression pointers and
16-bit lengths. The negative cache assembles records in a 64 KiB buffer and
stores their length in 16 bits.

### Part 6 — The smaller failures

CVE-2026-19630 and 19667 belong to a 2026 cluster of message-path bugs. The
release is the unit of patching; a single CVE cherry-pick leaves the rest of
the batch missing.

### Part 7 — The fundamental flaw

A record that fills the buffer exactly becomes zero bytes, is committed to the
cache, and aborts `named` when read. The other bug is a parser with no work
budget. Both are remotely reachable and both are fixed upstream.

### Part 8 — The patch that isn't in your branch

9.18.50 is the last vulnerable release of an end-of-life branch, not a fix. The
real fixed versions are 9.20.30 and 9.21.27; 9.21.26 fixes only 19667.

### Part 9 — From one query to a dead resolver

One chain needs a domain and a crafted negative answer; the other needs a
botnet and small packets. Neither needs credentials, and both end with every
client behind the resolver unable to resolve names.

### Part 10 — The way out

Upgrade to 9.20.30+ or 9.21.27+; migrate 9.18. Rate-limit, restrict recursion,
trim responses, add RPZ, and watch the QPS-versus-completions gap.

## PATCH/

This is **upstream's fix, not an OwlMan patch**. Four diffs were extracted
mechanically from ISC's `isc-projects/bind9`:

- `bind9-9.20-CVE-2026-19630.patch` — 62 files, from `5e8a2e1c76`.
- `bind9-9.21-CVE-2026-19630.patch` — 62 files, from `6b80ca9b19`.
- `bind9-9.20-CVE-2026-19667.patch` — 3 files, from `dbf08c8581`.
- `bind9-9.21-CVE-2026-19667.patch` — 3 files, from `a812d252ea`.

Each patch was applied to its exact upstream parent tree and every changed
file compared byte-for-byte with the fix commit's blob: 62/62, 62/62, 3/3, 3/3.
`PATCH/BUILD.md` carries provenance URLs, commit and tag SHAs, tarball hashes
and the verification method; `PATCH/build-patched.sh` reproduces the check.
The patches are provenance artefacts, not a supported backport: use the fixed
releases.

## Images

- Labeled heroes: `images/part1-hero.jpg`, `part2-userbase.jpg`,
  `part3-uses.jpg`, `part4-alternatives.jpg`, `part5-parser.jpg`,
  `part6-edges.jpg`, `part7-truncation.jpg`, `part8-versions.jpg`,
  `part9-chain.jpg`, `part10-fix.jpg`, plus `cover-banner.jpg`.
- Pure-graphics companions: `other_images/part1..10.jpg` (no text).
- Generators: `make-images.py`, `make-other-images.py`.

## Publication notes

- Topic: `core-infrastructure` (`6b05f6dcdb3012c767d50e70`); category 413;
  author **Site Admin**; user `20662f7bd5163d58b8a8cc15`.
- Ingest: `build-ingest.py` emits the mongosh payload; two figures per article
  (labeled hero at top, unlabeled companion before the closing Next).
- GitHub: **github.com/joomo-enterprises/bind9** — `main`, release
  **v1.0.0** with the docs + PATCH bundle
  `bind9-cve-2026-19630-19667-docs-and-patch.zip`.
- Download item: `6b11dbceb454e02b4df62f6a` — kind download,
  slug `bind9-cve-2026-19630-19667-documentation-set`,
  series `bind9-part-`, topic slug `core-infrastructure`, v1.0.0, 80 KB.
- Live: 10 articles under
  `https://owlman.info/article/core-infrastructure/bind9-part-0N-*`;
  every URL returns 200 with two `article-fig` blocks, and every image
  (root + `v1/`) returns 200.