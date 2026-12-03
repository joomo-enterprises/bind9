---
title: "The Resolver Under Everything: What BIND 9 Actually Is"
slug: bind9-part-01-the-resolver-under-everything
topic: core-infrastructure
part: 1
status: published
---

# Part 1 — The Resolver Under Everything: What BIND 9 Actually Is

![The resolver under everything](images/part1-hero.jpg)

*DNS is the one service every other service calls first. BIND 9 is the
software most of the Internet uses to answer that call — and in 2026 two
availability bugs in its message parser turned ordinary traffic into a way to
take it down.*

## What it is

BIND 9 — Berkeley Internet Name Domain — is the open-source DNS server
maintained by Internet Systems Consortium. Its daemon is `named`. It began life
at DEC in the 1980s, passed through the University of California and the
Internet Software Consortium, and has been the reference implementation of DNS
for so long that "BIND" and "name server" were once nearly synonyms.

It does two jobs that look similar and are not:

- **Authoritative service.** It holds zone files and answers for names it owns.
  Ask it for `www.example.com` and it replies from data an operator wrote.
- **Recursive resolution.** It answers for names it does not own by walking the
  DNS hierarchy — root, top-level domain, authoritative server — and caching
  the result for the next client.

One daemon can do both, or either, depending on configuration. That
flexibility is a large part of why it is everywhere.

## A plain-language analogy

Think of a librarian. An **authoritative** server is the librarian who owns the
books: you ask for a title, they check the shelf, and the answer comes from
their own collection. A **recursive resolver** is the librarian who owns almost
nothing but knows every other library in the world: they take your request, walk
the catalogue chain, fetch the answer, and keep a copy at the front desk for the
next person.

The second job is the dangerous one. The librarian must talk to strangers all
day, and every reply they accept is parsed by the same building. In BIND, that
parsing happens in C, in the `lib/dns` message path, and it is where both bugs
in this series live.

## One tiny example

An authoritative zone is a text file:

```
$TTL 300
@   IN SOA ns1.example.com. hostmaster.example.com. (
        2026120401 3600 900 604800 300 )
@   IN NS  ns1.example.com.
ns1 IN A   192.0.2.53
www IN A   192.0.2.80
```

`named.conf` points at it:

```
zone "example.com" {
    type primary;
    file "/etc/bind/db.example.com";
};
```

A query for the address returns the record:

```
$ dig +short www.example.com @192.0.2.53
192.0.2.80
```

That is the whole product from the outside. The complexity is on the wire: DNS
messages carry variable-length names, compression pointers, counted sections,
and 16-bit length fields. Every one of those is an invitation.

## Why it is in the corpus

The corpus scores the BIND pair at **7.09 — rank 7 of 26**, product coverage
**C=3**, uncovered **0.00**, category **AVAIL**. The two defects are:

- **CVE-2026-19630** — amplified resource exhaustion in inbound message
  processing. Crafted messages make `named` expand compressed names without a
  work limit; a small input consumes disproportionate CPU. CVSS 3.1 **7.5**,
  CWE-407.
- **CVE-2026-19667** — 16-bit length truncation in `dns_ncache_add()`. A
  negative answer that expands to exactly 65,536 bytes is stored as a zero-byte
  negative cache entry; reading it back aborts `named`. CVSS 3.1 **7.5**,
  CWE-197.

Both are availability bugs in the message-handling path. Both are fixed
upstream. Neither is fixed in the 9.18 branch, which reached end of life in
June 2026 — a correction this series carries in full.

## The shape of the series

Part 2 places BIND in the installed base. Part 3 walks what it does all day.
Part 4 compares it honestly with Knot, NSD, PowerDNS, Unbound and vendor DNS.
Part 5 opens the message parser. Part 6 marks the smaller 2026 failures around
it. Part 7 takes the two CVEs apart, including the 65,536-byte arithmetic and
the compression-pointer budget. Part 8 is the version story. Part 9 walks the
exploitation chains. Part 10 is the remediation ladder, with the verified
upstream patches.

**Next: Part 2 — sixty-five percent of the Internet on one upgrade path: who
actually runs BIND, and why patch lag is a structural problem.**