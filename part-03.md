---
title: "Every Service Fails at Once: What BIND Does All Day"
slug: bind9-part-03-every-service-fails-at-once
topic: core-infrastructure
part: 3
status: published
---

# Part 3 — Every Service Fails at Once: What BIND Does All Day

![Every service fails at once](images/part3-uses.jpg)

*A name server looks like a single-purpose daemon. In practice it is the
authoritative source, the recursive resolver, the DNSSEC validator, the zone
transfer endpoint and the policy enforcement point for everything else.*

## The obvious job

The core function is answering queries. A client sends a name, a type and a
class; the server returns records, a referral, or a negative answer. That much
is true of every DNS server ever written. BIND's distinction is how many
different jobs sit behind that one interface.

**Authoritative service.** For zones the operator owns, `named` loads a zone
file, builds an in-memory database, and answers from it. It handles delegation
(NS records and glue), wildcards, CNAME chains, DNAME, and the awkward cases
around empty non-terminals. A single BIND instance can host thousands of zones
and reload them without a restart.

**Recursive resolution.** For names it does not own, `named` starts at the
root, follows referrals, applies QNAME minimisation, validates DNSSEC if
configured, and caches the result according to TTLs. Recursion is what makes a
resolver useful and reachable by strangers.

**Caching.** The cache is not a side effect; it is the product. A resolver that
answers from cache is fast and cheap. A resolver that has to walk the hierarchy
for every query is slow and expensive. Negative caching — remembering that a
name does not exist — is part of the same machinery, and it is exactly where
CVE-2026-19667 lands.

## The jobs most people forget

**DNSSEC signing and validation.** BIND can sign zones (`dnssec-signzone`,
inline signing, key rollover) and validate answers. Validation means parsing
RRSIGs, DNSKEYs, DS records, NSEC and NSEC3 proofs — a second parser on top of
the first, with its own edge cases. The 2026 CVE batch is full of them.

**Zone transfers.** AXFR and IXFR move entire zones between servers, often over
TCP with TSIG authentication. A zone transfer is the largest message a DNS
server will legitimately handle, which makes it a useful stress case and a
useful hiding place.

**Dynamic updates.** DHCP servers, directory services and provisioning tools
send UPDATE messages to add and remove records. Every update is a signed,
structured message arriving from the network, and every field in it is parsed.

**Views and split horizon.** One BIND instance can serve different answers to
different clients — internal versus external, office versus VPN. Views are
powerful and easy to misconfigure; a query that lands in the wrong view can
leak internal names or deny legitimate ones.

**Response policy zones.** RPZ lets an operator override answers for named
zones — block malware domains, redirect blocked categories, rewrite results.
It sits in the resolution path and inspects every response, which means it
multiplies the work per query and adds another place where a malformed answer
can cause trouble.

**TSIG and GSS-TSIG.** Transaction signatures authenticate updates and
transfers. GSS-TSIG adds Kerberos, and concurrent GSS-TSIG traffic produced its
own 2026 crash (CVE-2026-94300).

## One interface, one parser

Every item above ends in the same place: `lib/dns/message.c` and the name/rdata
parsers. Authoritative answers, recursive responses, updates, transfers,
validated DNSSEC proofs and RPZ-inspected replies all arrive as DNS messages
with the same header, the same counted sections, the same compression pointers
and the same 16-bit length fields.

That is BIND's architectural bet: one mature, feature-complete daemon beats
five narrow ones, because authoritative and recursive service share the same
binary, ACLs, logging and tooling.

The cost: a bug in the shared parser is a bug in every feature at once.
CVE-2026-19630 is reachable
by any client that can send a query; CVE-2026-19667 is reachable by any
resolver that can be made to query an attacker-controlled zone. Neither needs
a special feature to be enabled. Both sit on the path that every query walks.

## The operational surface

The same breadth shows up in operations: zone files, `named.conf`, ACLs, keys,
DNSSEC state, logging, `rndc`, statistics and monitoring. Patching it is a
change to a system everything else depends on, which is why patch lag is
structural rather than lazy.

The next part compares BIND with tools that do less, and asks when less is
better.

**Next: Part 4 — the memory-safety tax: BIND against Knot, NSD, PowerDNS,
Unbound and the vendor stacks, including where each one wins.**