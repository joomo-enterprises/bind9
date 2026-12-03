---
title: "The Memory-Safety Tax: What BIND's Flexibility Costs"
slug: bind9-part-04-the-memory-safety-tax
topic: core-infrastructure
part: 4
status: published
---

# Part 4 — The Memory-Safety Tax: What BIND's Flexibility Costs

![The memory-safety tax](images/part4-alternatives.jpg)

*BIND wins on breadth: one daemon for authoritative and recursive service, with
views, RPZ and DNSSEC in the same binary. The bill arrives as a large C parser
surface that every client can reach.*

## The comparison, honestly

There is no shortage of DNS servers. The choice is which set of jobs you need
in one process, and how much code you will expose to the network to get them.

**BIND 9** does authoritative service, recursion, caching, DNSSEC signing and
validation, zone transfers, dynamic updates, TSIG, views, RPZ and encrypted
transport. It is the broadest single-binary option. It is also the largest
target: decades of features, a C codebase, and a parser that accepts input from
anyone who can reach it.

**Knot DNS** (CZ.NIC) is an authoritative-only server built for performance and
a small footprint. It has fast zone loading, automatic DNSSEC signing and a
clean configuration model. It is an excellent answer to "I run authoritative
service and nothing else." It is not a recursive resolver; Knot Resolver is a
separate product. Choosing Knot means two daemons for both roles — which some
operators prefer because it splits the exposure.

**NSD** (NLnet Labs) is the conservative authoritative choice: small,
long-lived, designed to do one job and do it predictably. It is fast, it is
well understood, and it has a much smaller feature surface than BIND. It does
not recurse. If your requirement is "serve these zones, never surprise me",
NSD is often the better engineering answer.

**PowerDNS** splits authoritative service and recursion into separate products,
and its authoritative server can use SQL, LDAP, DNS or pipe backends. That is a
real advantage where zone data lives in a database and provisioning is
automated. The trade is more moving parts: a database, a schema, a separate
recursor.

**Unbound** (NLnet Labs) is a recursive resolver with a modern codebase, good
DNSSEC validation and a strong security record. It does not serve authoritative
zones. For an enterprise that only needs a forwarder/resolver, Unbound is a
smaller and arguably safer target than BIND's full stack.

**Vendor DNS** — Infoblox, BlueCat, Microsoft DNS, appliance DNS — wins on
management, integration, support and accountability. It loses on cost,
openness and sometimes patch latency: you wait for a vendor build, not an
upstream release.

## Where BIND genuinely wins

- **One daemon, both roles.** Authoritative and recursive service from the same
  binary, with the same ACL model and the same logging.
- **Views.** Split-horizon DNS without a second product.
- **RPZ.** Policy enforcement in the resolution path.
- **Protocol coverage.** BIND tends to implement the RFCs first and completely,
  including the awkward corners.
- **Ecosystem.** Every distribution packages it and every DNS book documents it.
- **Anycast and scale.** It is proven at ISP and TLD scale.

## Where it loses

The parser is the price. BIND's breadth means every feature that parses network
input adds to the same attack surface. Knot, NSD and Unbound are not
memory-safe languages either — they are C and C++ — but they expose less code
to fewer roles. A resolver that cannot serve zones cannot be attacked through
zone-transfer parsing; an authoritative server that cannot recurse cannot be
made to chase an attacker-controlled delegation.

There is also an operational tax. BIND's configuration language is expressive
and easy to get subtly wrong; views, ACLs, RPZ, DNSSEC policy and logging
interact.

## The honest recommendation

If you need authoritative **and** recursive service with policy in one place,
BIND is still the default answer, and the 2026 fixes are straightforward once
you are on a supported branch.

If you need only authoritative service, Knot or NSD give you a smaller target
and a simpler operational model. If you need only recursion, Unbound does the
job with less code. If your zone data lives in a database and you automate
everything, PowerDNS is the natural fit.

The mistake is treating "BIND is everywhere" as "BIND is the right choice for
every role," or treating a smaller alternative as automatically safe. It is
smaller, not invulnerable. The next part opens the parser that both bugs share.

**Next: Part 5 — inside the message parser: headers, compression pointers,
16-bit lengths, and the negative cache path where a 65,536-byte record becomes
zero.**