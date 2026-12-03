---
title: "The Way Out: Patch, Rate-Limit, Restrict"
slug: bind9-part-10-the-way-out
topic: core-infrastructure
part: 10
status: published
---

# Part 10 — The Way Out: Patch, Rate-Limit, Restrict

![The way out](images/part10-fix.jpg)

*There is a real vendor fix for both bugs, and it is a small one. The hard part
is knowing which branch you are on, getting every resolver onto a supported
build, and keeping the controls that reduce the next bug's blast radius.*

## Step 1: get onto a fixed release

| Your branch | Action |
|---|---|
| 9.21.x | Upgrade to **9.21.27** or later (9.21.28 is current). |
| 9.20.x | Upgrade to **9.20.30** or later (9.20.31 is current). |
| 9.18.x | **No fix exists.** 9.18 is EOL; migrate to 9.20 or 9.21. |
| 9.11 and older | EOL and affected. Migrate. |
| Distribution build | Check the package changelog for the CVE IDs, not just the version string. |

9.21.26 fixes CVE-2026-19667 but not CVE-2026-19630. 9.21.27 fixes both.
9.20.29 fixes 19667; 9.20.30 fixes both. If you are on a 9.20 build between
those two releases, you are half-patched.

Verify what is actually running:

```
named -V
dig @127.0.0.1 version.bind chaos txt
rpm -q --changelog bind9 | grep -i cve
apt changelog bind9
```

Then check the ISC advisory for the exact fixed release, and check whether your
distribution's build is based on it. A backport can carry the fix under an
older upstream version; a version string alone cannot prove it.

## Step 2: rate-limit the resolver

Response rate limiting (RRL) is the single most effective resolver-side control
for amplification-style attacks, and it is free:

```
rate-limit {
    responses-per-second 20;
    errors-per-second 5;
    nxdomains-per-second 5;
    all-per-second 200;
    window 5;
    slip 2;
    exempt-clients { 192.0.2.0/24; };
};
```

Tune the numbers to your query profile. The goal is not to stop legitimate
traffic; it is to cap the work one client or one query shape can cause. For
CVE-2026-19630 specifically, RRL limits the sustained rate of pathological
queries even before the patched parser rejects them.

## Step 3: restrict recursion

If a server is authoritative only, turn recursion off:

```
recursion no;
```

If it is a resolver, restrict who may use it:

```
acl trusted { 10.0.0.0/8; 192.0.2.0/24; };
allow-recursion { trusted; };
allow-query-cache { trusted; };
```

This removes the open-resolver exposure that makes both bugs remotely
reachable from anywhere. It does not fix the bugs — a compromised client inside
the ACL can still trigger them — but it shrinks the population that can try.

## Step 4: reduce the consequences

- **`minimal-responses yes;`** trims unnecessary records from responses and
  reduces the parsing and processing surface on both sides.
- **Response policy zones** let you override answers for critical names, which
  limits the damage from a wrong or missing answer.
- **Split views** keep internal names out of external answers.
- **Anti-DDoS** in front of public authoritative service is correct and
  complete for volumetric attacks. It does nothing for an internal resolver,
  and it cannot stop a single 65,536-byte answer. Do not mistake it for a patch.

## Step 5: monitor the signals

- Query rate versus completed rate: a widening gap means work is piling up.
- CPU per query: a rising ratio is the amplification signature.
- Per-source query shapes: top-N names and message sizes.
- `named` restarts and assertion failures: any unexplained restart on a
  vulnerable build is a candidate.
- Cache anomalies: zero-length negative entries, NXDOMAIN bursts for names that
  resolve elsewhere.

## The patch artefact

The download bundle for this series carries the real upstream fixes, not an
OwlMan-authored patch. There are four diffs:

- `bind9-9.20-CVE-2026-19630.patch` — 62 files, from upstream commit
  `5e8a2e1c76`.
- `bind9-9.21-CVE-2026-19630.patch` — 62 files, from `6b80ca9b19`.
- `bind9-9.20-CVE-2026-19667.patch` — 3 files, from `dbf08c8581`.
- `bind9-9.21-CVE-2026-19667.patch` — 3 files, from `a812d252ea`.

Each was applied to its exact upstream parent tree and every changed file
compared byte-for-byte with the fix commit's blob. All 62, 62, 3 and 3 files
matched. The patches are provenance artefacts: the supported remediation is the
release, not a hand-applied diff on a production server.

## The bottom line

CVE-2026-19667 is a 16-bit length that wraps at exactly 65,536; CVE-2026-19630
is a parser with no work budget. Both are fixed by small upstream changes. They
matter because DNS is the shared dependency, the installed base is old, and the
9.18 branch many enterprises standardised on will never receive them.

Patch the branch you are actually on. Rate-limit the resolver. Restrict who can
ask. Then assume the next parser bug is already in the queue.

**Next: the documentation set — all ten parts and the verified upstream patches
are bundled in the download item below.**