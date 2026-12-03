# BIND 9 CVE-2026-19630 / CVE-2026-19667 — upstream fix

**This is upstream's fix, not an OwlMan patch.** Every hunk in the four `.patch`
files was extracted mechanically from commits in ISC's
`isc-projects/bind9` repository. Nothing was hand-written, re-implemented or
"improved". The patches are published for provenance and reproducibility; the
supported remediation is the fixed release, not a hand-applied diff on a
production server.

## The two defects

| CVE | Title | Weakness | CVSS 3.1 | Fixed |
|---|---|---|---|---|
| CVE-2026-19667 | Remote assertion failure via 16-bit length truncation in `dns_ncache_add()` | CWE-197 | 7.5 | 9.20.29, 9.21.26 |
| CVE-2026-19630 | Amplified resource exhaustion in inbound message processing | CWE-407 | 7.5 | 9.20.30, 9.21.27 |

Both are availability bugs in the inbound DNS message path.

- **19667**: `dns_ncache_add()` assembles negative cache records in a 64 KiB
  stack buffer and stores each length in the 16-bit `dns_rdata_t.length`. A
  record that fills the buffer exactly (65,536 bytes after decompression) is
  stored as zero bytes, passes the slab size checks, is committed to the cache,
  and aborts `named` when read back.
- **19630**: the name decompressor followed compression pointers with no work
  budget. A crafted message with many names sharing a pointer chain caused
  disproportionate CPU and memory use. The fix bounds pointer follows per
  message and per name and answers FORMERR when the budget is exhausted.

## Affected and fixed versions

From the ISC advisories (verified 2026-12-04):

| Branch | 19667 | 19630 |
|---|---|---|
| 9.21 | affected 9.21.0–9.21.25; fixed **9.21.26** | affected 9.21.0–9.21.26; fixed **9.21.27** |
| 9.20 | affected 9.20.0–9.20.27; fixed **9.20.29** | affected 9.20.0–9.20.29; fixed **9.20.30** |
| 9.18 and older | affected through 9.18.50; **EOL, no fix** | affected through 9.18.50; **EOL, no fix** |

9.18 reached end of life in June 2026; 9.18.50 (17 June 2026) is its final
release and is affected by both CVEs. There is no 9.18.51. The `9.18.50` that
the corpus names as a fixed version is therefore the last vulnerable build, not
a fix.

## Provenance

Repository: <https://gitlab.isc.org/isc-projects/bind9>

### CVE-2026-19630

| Item | Value |
|---|---|
| 9.20 merge commit (marker) | `5e8a2e1c76a2541d74910a44d548a545b5b7ad9c` |
| 9.20 content commit | `b606d21aafd528d64d87e613d3cc86ceb9ba1dc9` — "Limit how many compression pointers a message may make us follow" |
| 9.20 parent (pre-fix) | `1e1d0d42b596de096336244a76127829d4f1ea36` |
| 9.21 merge commit (marker) | `6b80ca9b191aa6c0f54b4733c4cdd90e9f978d7a` |
| 9.21 content commit | `0405d33e2ad3d3480fbe668a6e6502113b8dfeab` |
| 9.21 parent (pre-fix) | `13fe8e97f81ae6e2ec21d5c8e3c56c880c472eac` |
| Fix release | 9.20.30 (2026-10-21), 9.21.27 (2026-10-21) |

Commit URL:
<https://gitlab.isc.org/isc-projects/bind9/-/commit/5e8a2e1c76a2541d74910a44d548a545b5b7ad9c>
and
<https://gitlab.isc.org/isc-projects/bind9/-/commit/6b80ca9b191aa6c0f54b4733c4cdd90e9f978d7a>

### CVE-2026-19667

| Item | Value |
|---|---|
| 9.20 merge commit (marker) | `dbf08c8581b79d3abf3bca5f6f6b15d1e31ef8a9` |
| 9.20 content commit | `e670209083097620251a02e235d5b79af32155ea` — "Reject negative cache records that do not fit in a dns_rdata_t" |
| 9.20 test commit | `a41bbfbd4127852c870d7298144acc3a1e0229d6` — "Test that an oversized negative cache record is rejected" |
| 9.20 parent (pre-fix) | `c966177f6c8162cbe0e24a8eff2c237c69b674bb` |
| 9.21 merge commit (marker) | `a812d252eaf5e7a6d228a68a758b9fe5d12551db` |
| 9.21 content commit | `8b20ed0a647cd1e9efc3bf442fc5d898f6a4de57` |
| 9.21 test commit | `a82c98e5db5b0ca3e2a1e2f42bcd7374d0235f70` |
| 9.21 parent (pre-fix) | `7fd25ab3b55b1f514a363ffce2735b42b7b361c9` |
| Fix release | 9.20.29 (2026-09-16), 9.21.26 (2026-09-16) |

Commit URL:
<https://gitlab.isc.org/isc-projects/bind9/-/commit/dbf08c8581b79d3abf3bca5f6f6b15d1e31ef8a9>
and
<https://gitlab.isc.org/isc-projects/bind9/-/commit/a812d252eaf5e7a6d228a68a758b9fe5d12551db>

The changelog entries in the fixed releases name the same commits:
`doc/changelog/changelog-9.20.30.rst` cites `5e8a2e1c76a`;
`changelog-9.21.27.rst` cites `6b80ca9b191`; `changelog-9.20.29.rst` cites
`dbf08c8581`; `changelog-9.21.26.rst` cites `a812d252ea`.

## Patch files

| File | Files changed | Diffstat | SHA-256 |
|---|---|---|---|
| `bind9-9.20-CVE-2026-19630.patch` | 62 | +934 −268 | `a4fa45e350eefcc06714bb85a473c0b3c3539cee7bc10d2c9671c94512ad3b7a` |
| `bind9-9.21-CVE-2026-19630.patch` | 62 | +776 −259 | `313b0dbfb48996799980645f0e964cc18ae68af0bd432078a02cd8fd1148b70e` |
| `bind9-9.20-CVE-2026-19667.patch` | 3 | +348 −3 | `33d13e114b841e44c8569bf18313a230aca0ec5a59aebcebce08d8051b34d649` |
| `bind9-9.21-CVE-2026-19667.patch` | 3 | +333 −3 | `4c59e24d0dea59f9f765915f7f8f0d0efc0bc043a8f30182706d80c23635d35a` |

The 19630 changes touch 62 files because the decompression context changes
from an enum passed by value to a struct passed by pointer; every RDATA parser
that calls `dns_rdata_fromwire()` is updated mechanically. The semantic change
is small and concentrated in `lib/dns/name.c`, `lib/dns/message.c` and
`lib/dns/include/dns/compress.h`.

The 19667 change is concentrated in `lib/dns/ncache.c`, plus a new unit test
(`tests/dns/ncache_test.c`) and its build-system entry. The code change:

1. shrinks `unsigned char data[65536]` to `data[UINT16_MAX]`;
2. adds `if (r.length > DNS_RDATA_MAXLENGTH) return ISC_R_NOSPACE;` before
   storing the length;
3. rejects duplicate SOA records and singleton RRsets with more than one
   record.

## Verification performed

Method: for each patch, export the exact parent commit to a clean directory
(`git read-tree` + `git checkout-index -a`, which includes the
`doc/dev` files that `git archive` and release tarballs omit), apply the patch
with `patch -p1`, then compare every changed file byte-for-byte against the fix
commit's blob (`git show <fix>:<path>`).

| Patch | Files in patch | Byte-identical | Result |
|---|---|---|---|
| 9.20 / 19630 | 62 | 62 | pass |
| 9.21 / 19630 | 62 | 62 | pass |
| 9.20 / 19667 | 3 | 3 | pass |
| 9.21 / 19667 | 3 | 3 | pass |

All patches applied cleanly to their exact parent trees (exit 0, no fuzz on the
code files). `./build-patched.sh --verify` reproduces this check.

**Important caveat:** the exact parent of each fix commit is a commit on ISC's
security branch, not the released vulnerable tarball. The 9.20.29 and 9.21.26
tarballs contain other commits that landed between the release tag and the fix
parent. Applying these diffs to a release tarball is therefore **not**
guaranteed to reproduce the fixed release; in testing, 10 of the 60 code files
in the 19630 patch differed after application to the 9.20.29 tarball because
other security-branch commits touched the same files. Treat these patches as
provenance artefacts, not as a supported backport path. Use 9.20.30+ / 9.21.27+.

## Release tarballs (source of the fixed files)

| Release | URL | SHA-256 |
|---|---|---|
| 9.20.27 | <https://downloads.isc.org/isc/bind9/9.20.27/bind-9.20.27.tar.xz> | `145ab7a50b33a06d9d488b5e668c887e754f42acf8954e2b5dc7e238b080e4a0` |
| 9.20.29 | <https://downloads.isc.org/isc/bind9/9.20.29/bind-9.20.29.tar.xz> | `587029508b3b1b43229fae416c97e5543aba45809cefaca98a5004a02a5736c1` |
| 9.20.30 | <https://downloads.isc.org/isc/bind9/9.20.30/bind-9.20.30.tar.xz> | `9e1443a40a72a30272cbc3196d020a6b2e26937111c83e59e101e82e1e3b4fef` |
| 9.21.25 | <https://downloads.isc.org/isc/bind9/9.21.25/bind-9.21.25.tar.xz> | `8e01712ba7f59515be41981d27e8ec6c9b5d196fc681f8d14a163deea686d7b8` |
| 9.21.26 | <https://downloads.isc.org/isc/bind9/9.21.26/bind-9.21.26.tar.xz> | `bec622d80eeaa5a97b3cebc2afb6545c888e6e5fca98f63b04fd958d26463d7b` |
| 9.21.27 | <https://downloads.isc.org/isc/bind9/9.21.27/bind-9.21.27.tar.xz> | `a579fee35da9042b656edcc41580f822c08604d9a5710cec958e8490d7eba306` |

Tag objects and peeled commits:

| Tag | Tag object | Commit |
|---|---|---|
| v9.20.27 | `3371163ce5a0237a4ab519c2d3d52171a760ed64` | `74d0754dbea43cfe3c2135aa6dc4923ca1ef86b6` |
| v9.20.29 | `f96621d433e65469b420bfa0f98aaac8ed436293` | `c3d4465e57f2771d780c82f413d4dc4cc779fb64` |
| v9.20.30 | `f067265c47dd138d83be5e6f30e250e82be733bf` | `769c3fb93a0a06b2f1f44b5156c4f7e52f57ef78` |
| v9.21.25 | `045b5d983bfc2489f5c0125bc0c53ab766aa5fea` | `d6bef71720e5bba038bb0650fd7b67d37f6e36ce` |
| v9.21.26 | `de83f5863cd0f77a9af74e830fd86b11e27620fa` | `7e5d38dde49e2eb12efb76e645016930f825e3a6` |
| v9.21.27 | `e45591fc104350255d9f8a52645e1dea16964c88` | `8ca7281b640bb71007581355806563971eef897b` |

## Build

`build-patched.sh` has two modes.

```
./build-patched.sh --verify 9.20 19630
./build-patched.sh --build  9.21 19667
```

`--verify` clones the repository into `./work`, checks out the exact parent,
applies the patch, and compares every patched file against the fix commit. It
prints `PASS n/n files byte-identical` and exits 0.

`--build` does the same and then runs BIND's autotools build:

```
autoreconf -fi
./configure --prefix="$PWD/install" --disable-doh
make -j"$(nproc)"
```

Build dependencies: C compiler, make, autoconf, automake, libtool, pkg-config,
OpenSSL headers, libuv headers. The build was **not** run in the preparation of
this package; the verification is byte-identity, and the upstream commits
passed ISC's own CI. No live `named` proof-of-concept was run.

## What this does not prove

- It does not prove a compiled binary is safe; it proves the source diff is
  upstream's and that it reproduces the upstream fix commit's blobs.
- It does not cover 9.18. That branch is EOL and has no fix.
- It does not replace the advisory. Read
  <https://kb.isc.org/docs/cve-2026-19630> and
  <https://kb.isc.org/docs/cve-2026-19667> before acting.