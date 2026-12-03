---
title: "From One Query to a Dead Resolver: The Exploitation Chains"
slug: bind9-part-09-from-one-query-to-a-dead-resolver
topic: core-infrastructure
part: 9
status: published
---

# Part 9 — From One Query to a Dead Resolver: The Exploitation Chains

![From one query to a dead resolver](images/part9-chain.jpg)

*Neither bug needs credentials. One needs a domain and a crafted negative
answer; the other needs a botnet and small packets. Both end with every client
behind the resolver unable to resolve names.*

## CVE-2026-19667: seven steps

1. **Control an authoritative server.** Register a domain, or compromise one.
   The attacker needs a zone the target resolver will query, not a trusted one.
2. **Craft the negative answer.** The authority section repeats one SOA record,
   with MNAME and RNAME compressed against a long QNAME. On decompression the
   assembled negative cache record reaches exactly 65,536 bytes while the wire
   message stays much smaller.
3. **Make the resolver ask.** Send mail, get a user to click a link, host an
   image, or wait for a scheduled job. Any path that makes the resolver query
   the zone works.
4. **`dns_ncache_add()` truncates.** The 65,536-byte length is stored in a
   16-bit field and becomes zero. The zero-length record passes the slab size
   checks.
5. **The entry is committed.** The cache now holds a structurally invalid
   negative record that looks valid by size.
6. **The next read aborts.** A later query for that name reads the entry,
   trusts the zero length, walks a zero-byte buffer, and hits an assertion.
   `named` terminates.
7. **Every client loses resolution.** The resolver restarts, and the attacker
   can repeat. The entry may survive or be rebuilt.

The precondition is recursion. A resolver that never queries the attacker's
zone cannot be reached this way. Restricting recursion is a real control, but
not complete: a compromised client inside the allowed range can still trigger
the query.

## CVE-2026-19630: six steps

1. **Send small structured messages.** Each message contains many names whose
   compression pointers point into a shared chain. The message is small; the
   decompression work is not.
2. **Each message consumes disproportionate CPU and memory.** There is no
   per-message work budget in the vulnerable code, so the ratio of work to bytes
   is attacker-controlled.
3. **Worker threads saturate.** `named` uses a pool of worker loops; when they
   are all expanding names, new queries queue.
4. **Legitimate queries time out.** Clients see SERVFAIL, timeouts, or slow
   answers. The resolver is still running, but it is not serving.
5. **Every dependent service degrades.** TLS, HTTP, mail, SSO and monitoring
   fail together because they all need name resolution.
6. **Repeat to keep it down.** A botnet can sustain the pressure with modest
   traffic, because the amplification is in server work, not response volume.

The precondition is reachability. An open resolver is ideal; a large client
population is enough, because the attacker only needs a foothold on one client.

## What the attacker does not need

- No valid DNSSEC signatures.
- No TSIG key.
- No zone transfer access.
- No prior knowledge of the resolver's cache.
- No exploit code beyond a crafted DNS message.

Both bugs are reachable by ordinary protocol traffic. That is what makes them
low-bar availability bugs: there is no authentication on a recursive query to
break.

## Detection

**For 19630**, the signature is a divergence between input rate and completed
work: queries per second arriving stays flat or rises, while queries per second
answered falls and CPU is pinned. Per-source analysis shows a small set of
structurally identical queries. `dnstap` or query logging at the edge of the
resolver can capture the shape without full debug logging.

**For 19667**, the signature is an assertion failure in `named` shortly after a
query for a name in an attacker-controlled zone. The cache may contain a
negative entry with zero-length rdata. `rndc dumpdb -cache` can show it.

**What is not detectable**: a successful attack that only causes a brief
restart looks like a random daemon failure. If `named` restarts without an
obvious cause, check the version and the cache.

## Active exploitation

ISC states that CVE-2026-19630 was found in internal testing and that it is not
aware of active exploits. CVE-2026-19667 credits Rintaro Kawasugi and likewise
says no active exploits are known. No public proof-of-concept was found. That
is a statement about the record, not a guarantee about the future.

**Next: Part 10 — the way out: upgrade to a supported branch, rate-limit the
resolver, restrict recursion, and verify the patch you actually installed.**