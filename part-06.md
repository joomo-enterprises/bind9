---
title: "The Smaller Failures: A Year of Parser Bugs in One Daemon"
slug: bind9-part-06-the-smaller-failures
topic: core-infrastructure
part: 6
status: published
---

# Part 6 — The Smaller Failures: A Year of Parser Bugs in One Daemon

![The smaller failures](images/part6-edges.jpg)

*CVE-2026-19630 and CVE-2026-19667 are not isolated defects. They belong to a
2026 cluster of BIND bugs that all live in the same message-handling path — and
that cluster is the argument for patching the release, not the CVE.*

## One release, several CVEs

The 9.20.30 release notes of 21 October 2026 list security fixes for
CVE-2026-19630, CVE-2026-94300, CVE-2026-96888 and CVE-2026-97313, among
others. The 9.20.29 release of 16 September 2026 carries CVE-2026-19667 plus a
set of DNSSEC and cache fixes. The pattern is not one bug per year; it is a
steady stream of edge cases found by fuzzing, internal testing and external
reporters.

A few of the neighbours are worth naming, because they show the shape of the
class:

- **CVE-2026-19662** — a use-after-free in the qpcache NOQNAME proof path
  crashes a recursive resolver.
- **CVE-2026-19666** — DNS64 with `break-dnssec yes` can hit an assertion
  failure when the answer comes from cache.
- **CVE-2026-19668** — validating crafted DNSSEC responses can consume
  excessive CPU; the fix bounds DS-to-DNSKEY matching.
- **CVE-2026-75029** — repeated SOA, CNAME and DNAME records in a message are
  now discarded during parsing. This one interacts directly with the negative
  cache bug: the 19667 test notes that the parser now collapses repeated
  identical SOA records, so a response can no longer be made to reach the
  65,536-byte limit through that route.
- **CVE-2026-77119** — an NSEC3 insecure-referral proof can use unrelated
  cached NSEC3 RRsets, a DNSSEC downgrade.
- **CVE-2026-80274** — a crash on wildcard answers carrying both NSEC and NSEC3
  proofs.
- **CVE-2026-81736** — cached SVCB/HTTPS AliasMode trees can exhaust resolver
  CPU.
- **CVE-2026-94300** — concurrent GSS-TSIG messages corrupt memory and
  terminate `named`.
- **CVE-2026-96888** — a possible crash with redirect and strict
  QNAME-minimisation.
- **CVE-2026-97313** — a bug when resuming from a query initiated by RPZ.

That is not a complete list. It is enough to show that the message path,
the DNSSEC proof path and the cache are one continuous surface, and that fixes
arrive in bundles.

## Why "only a DoS" is not small

The instinct to rank availability bugs below memory corruption is reasonable in
general and wrong here. A DNS resolver is not a workload that degrades
gracefully. When it stops answering, every client behind it loses the ability
to resolve names, which means TLS, HTTP, mail, SSO, package updates and
monitoring fail at the same time. The blast radius is the estate, not the
daemon.

CVE-2026-19667 is worse than a clean crash in one respect: the bad state is
written to the cache before the crash. The resolver stores a zero-byte negative
entry, and the abort happens when that entry is read. Between those two
moments, the cache contains a record that is structurally invalid but
size-valid. The failure is delayed, which makes it harder to attribute.

## The patch-bundle problem

Here is the operational lesson. An operator who reads "CVE-2026-19630: upgrade
to 9.20.30" and backports only that commit is not running 9.20.30. They are
running a custom tree with one fix and an unknown number of missing neighbours.
The same release also fixes GSS-TSIG corruption and RPZ/QNAME-minimisation
crashes. Selective backporting is how a fleet stays half-patched for years.

The counter-argument — "we cannot take a new minor release because of change
control" — is real. But it is a reason to plan the upgrade, not a reason to
believe a single cherry-pick is equivalent. BIND's security fixes are tested
together; the release is the unit.

## The cumulative effect

Each individual bug is a footnote. Together they describe a codebase where the
parser is under constant adversarial pressure, and where the same 1983 design
decisions — counted sections, compression pointers, 16-bit lengths — keep
producing new edge cases.

That is not an argument that BIND is uniquely bad. It is an argument that any
DNS server with this feature set will keep producing this class of bug, and
that the operator's job is to keep the upgrade path short enough to absorb the
next one.

The next part takes the two headline bugs apart in detail.

**Next: Part 7 — the first and most fundamental flaw: 65,536 bytes that become
zero, and a message parser with no work budget.**