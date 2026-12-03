---
title: "Sixty-Five Percent of the Internet on One Upgrade Path"
slug: bind9-part-02-sixty-five-percent-of-the-internet
topic: core-infrastructure
part: 2
status: published
---

# Part 2 — Sixty-Five Percent of the Internet on One Upgrade Path

![Sixty-five percent of the Internet](images/part2-userbase.jpg)

*BIND is not a niche daemon. It is the default name server for a large share of
the Internet, which means one parser bug is not one organisation's outage — it
is a shared dependency with a shared patch schedule.*

## The number, and what it means

Infoblox's survey of Internet name servers has put BIND at roughly **65%** of
the total. ISC itself claims more than **80% of the DNS software market**. The
two numbers measure different things — responding servers versus shipped
software — and neither is a census. Treat them as orders of magnitude.

The order of magnitude is the point. DNS is the only protocol every other
service depends on. If name resolution fails, TLS fails, HTTP fails, mail
fails, SSO fails, and every monitoring system that checks things by hostname
reports a total outage at the same moment. A resolver is a single point of
failure for an entire estate's ability to use the network at all.

## Where it actually sits

BIND appears in several populations that are easy to conflate:

- **Public authoritative service.** Registrars, hosting providers, TLD
  operators, root servers — Internet-facing by definition, usually anycast.
- **Enterprise recursive resolvers.** The pair of servers in a data centre that
  every laptop, server, and container asks first. These are rarely
  Internet-facing and almost never anycast.
- **ISP resolvers.** Large, high-query-rate, serving millions of subscribers,
  often with heavy caching and policy layers.
- **Embedded and appliance deployments.** Firewalls, load balancers, NAS
  boxes, and lab equipment that bundle a DNS server nobody remembers is there.
- **Distribution defaults.** `bind9` is still the package many Linux
  administrators install first, and it arrives enabled.

The same code runs in all five. Exposure differs — an authoritative-only server
never recurses — but the parser is the same parser.

## The invisible installed base

Most BIND servers are not inventoried as BIND servers. They are "the DNS
servers", "the domain controllers' forwarders", "the appliance", or "that
Ubuntu box in rack 4". The software version is whatever shipped with the image
and whatever the last administrator patched — often years apart.

This is the structural problem behind both CVEs. The advisory can be perfect
and the vulnerable population can still be enormous, because nobody knows it is
there. A name server is supposed to be boring, rarely touched, and change
control treats it as a risk rather than a routine update.

Then the branch reaches end of life. BIND 9.18 — the Extended Support Version
that many enterprises standardised on — ended in **June 2026** with 9.18.50 as
its final release. Both of this series' CVEs list 9.18.50 as affected. The
corpus's "upgrade to 9.18.50" advice therefore points at the last vulnerable
build of a dead branch, not a fix.

## Two populations, two threat models

The distinction matters for everything that follows:

**Authoritative operators** buy scrubbing. A volumetric flood against a public
authoritative server is absorbed at the edge by Cloudflare, Akamai, AWS Shield
or an ISP's anti-DDoS service. That is a genuine, complete mitigation for the
classic reflection attack, and it is why the corpus scores coverage **C=3**.

**Internal resolver operators** have no edge to scrub. The resolver sits behind
the estate and serves clients on the LAN. The controls that work are BIND's own:
response rate limiting, per-client query limits, restricted recursion, and a
short upgrade path. For this population the real coverage is **C=1** — you are
relying on the vendor patch and on configuration, not on a purchase.

The corpus compresses both into one score. The honest reading is that BIND is
C=3 if you are an authoritative operator buying scrubbing, and C=1 if you are
an enterprise running an internal resolver. Same software, different exposure,
different remediation.

## Why share is risk

A 65% share means an attacker does not need to target you. They can target the
software you run and let the population do the work. A patch release is also a
coordination event: distributions rebuild, appliance vendors respin, enterprises
retest, and the unpatched tail stretches for months.

That tail is where both bugs live: the installed base is large, old, and
invisible.

**Next: Part 3 — every service fails at once: what BIND actually does all day,
from authoritative answers to recursion, DNSSEC and zone transfers.**