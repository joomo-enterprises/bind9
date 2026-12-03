---
title: "The Patch That Isn't in Your Branch: BIND's 9.18 End-of-Life Trap"
slug: bind9-part-08-the-patch-that-isnt-in-your-branch
topic: core-infrastructure
part: 8
status: published
---

# Part 8 — The Patch That Isn't in Your Branch: BIND's 9.18 End-of-Life Trap

![The patch that isn't in your branch](images/part8-versions.jpg)

*The corpus says both bugs are fixed in 9.18.50 and 9.21.27. The first half is
wrong: 9.18.50 is the last release of an end-of-life branch, published four
months before the advisories, and it is affected by both.*

## The real matrix

From the ISC advisories, verified against the release directories:

| CVE | Affected | Fixed | 9.18 status |
|---|---|---|---|
| CVE-2026-19667 | 9.11.0 → 9.18.50; 9.20.0 → 9.20.27; 9.21.0 → 9.21.25 | 9.20.29, 9.21.26 (and 9.20.29-S1) | affected, **no fix** |
| CVE-2026-19630 | 9.11.0 → 9.18.50; 9.20.0 → 9.20.29; 9.21.0 → 9.21.26 | 9.20.30, 9.21.27 (and 9.20.30-S1) | affected, **no fix** |

The 9.18 branch reached end of life in **June 2026**. Its final release,
9.18.50, is dated **17 June 2026** — before CVE-2026-19667 was published
(16 September) and four months before CVE-2026-19630 (21 October). There is no
9.18.51. ISC's advisory note is explicit: it patches only currently supported
versions, and lists EOL versions as affected where it can.

So the corpus's remediation row — "Upgrade: 9.18.50 / 9.21.27" — sends a 9.18
operator to the last vulnerable build of a dead branch. The correct answer for
9.18 is not an upgrade within 9.18; it is a migration to 9.20 or 9.21.

The 9.21 side is also slightly off: CVE-2026-19667 was fixed in **9.21.26**, not
9.21.27. 9.21.27 is the fix for CVE-2026-19630. An operator who upgrades to
9.21.26 gets the negative-cache fix but not the compression-amplification fix;
an operator who upgrades to 9.21.27 gets both.

## The branch landscape

- **9.18** — Extended Support Version, EOL June 2026, final 9.18.50, affected
  by both CVEs, no further fixes.
- **9.20** — stable branch. 9.20.29 fixed 19667; 9.20.30 fixed 19630. Current
  at the time of writing: **9.20.31**, released 18 November 2026.
- **9.21** — current branch. 9.21.26 fixed 19667; 9.21.27 fixed 19630. Current:
  **9.21.28**, released 18 November 2026.
- **9.11 and older** — long EOL, listed as affected, no fixes.

The current releases have already moved past the fix versions. That is normal
and healthy: it means the branch is alive. It also means "I am on 9.20.30" is
not the end state; it is the minimum.

## The version-string problem

Version numbers are not a reliable patch indicator once distributions are
involved. Debian, Ubuntu, RHEL and SUSE routinely backport security fixes into
older upstream versions and encode the patch level in their own package
revision (`9.18.50-1ubuntu1.2`, for example). Two servers can both report
"9.18.50" and have different vulnerability status.

Check three things, not one:

1. **The daemon's own build string:** `named -V` prints the version and the
   build options. `dig @127.0.0.1 version.bind chaos txt` prints what the server
   is willing to disclose.
2. **The package changelog:** `apt changelog bind9`, `rpm -q --changelog bind9`,
   or the distribution's CVE tracker. Look for the CVE identifiers, not just the
   version.
3. **The actual vendor advisory:** ISC's knowledge base article for each CVE
   lists the fixed releases. If your distribution has not shipped a build based
   on one of them, you are relying on a backport you have not verified.

## The hidden fleet

The hard part is not the server you know about. It is the resolver in a
container image built two years ago, the appliance with an embedded BIND that
nobody patches, the lab machine running a distribution that stopped updating,
and the secondary server that was supposed to be decommissioned.

A version inventory is the prerequisite for remediation. Without it, "we
patched BIND" means "we patched the ones we remembered."

## What the sprawl teaches

A single vendor fix is not a fleet fix. The gap between "upstream released
9.20.30" and "every resolver I depend on is running a fixed build" is measured
in months, and it is filled with distribution rebuilds, change windows,
appliance vendors and forgotten systems.

The next part walks the exploitation chain for both bugs, including what an
attacker needs and what the resolver does at each step.

**Next: Part 9 — from one query to a dead resolver: the two exploitation
chains, their preconditions, and the telemetry that catches them.**