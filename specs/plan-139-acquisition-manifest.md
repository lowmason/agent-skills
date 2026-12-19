# Plan 139 acquisition manifest

**Draft for review · 2026-12-18 · Option D · No acquisition authority**

The [owner decision](plan-139-tart-capability-decision.md) limits this proposal to one offline Ubuntu Server ARM64 baseline. The [tooling determination](plan-139-qualification-tooling.md) identifies which controls depend on it. All entries are candidates. No artifact bytes have been verified here.

## Acquisition boundary

Prefer a local clean image with verifiable origin, configuration and equivalent installed inventory. Local availability remains unresolved. Deduct verified local inputs before requesting any acquisition. Keep the existing Tart 2.43.0 installation outside the bundle. Its prior identification by metadata does not establish binary integrity.

Propose one host-only acquisition window with explicit owner, UTC limits, sources, allowed files, destination outside the repo, $0 ceiling and stop conditions. Separate permission is required even for public artifacts. No guest network, authenticated registry, repository contents, personal material or evaluation inputs. No installation during acquisition.

| Item | Source and selection | Evidence needed before use |
|---|---|---|
| Installation medium if necessary | [Canonical ARM64 release directory](https://cdimage.ubuntu.com/releases/24.04/release/) · `ubuntu-24.04.5-live-server-arm64.iso`, `SHA256SUMS`, `SHA256SUMS.gpg` | Authenticate the signing key independently, verify the [signed manifest](https://documentation.ubuntu.com/security/software-integrity/image-verification/) and match the exact ISO row. Bind the key fingerprint and digest. |
| Guest packages missing from the chosen installation | [Ubuntu ports](https://ports.ubuntu.com/ubuntu-ports/) · Noble arm64 and all, including applicable updates and security pockets. Roots are git, systemd, apparmor, policy utilities and auditd if required for observation. Include the guest firewall utility if selected. | Retain current authenticated InRelease or signed Release, matching Packages indexes and each selected .deb. Verify [APT trust and hashes](https://manpages.ubuntu.com/manpages/noble/en/man8/apt-secure.8.html). Bind exact versions, architectures and dependencies including Pre-Depends against the actual installation profile. |
| Interpreter | [Astral releases](https://github.com/astral-sh/python-build-standalone/releases) · standard GIL CPython 3.13 patch release, [aarch64-unknown-linux-gnu](https://github.com/astral-sh/python-build-standalone/blob/main/docs/running.rst), install-only archive | Bind release tag, exact filename, authenticated publisher digest and provenance. Confirm glibc compatibility, bundled offline installer or separately accounted bootstrap, sqlite3 extension and linked SQLite library. Leave system Python intact. |
| Test dependencies | Five proposed PyPI wheels below | Reconcile target metadata, provenance, cutoff and byte hashes. No extras or ambient plugins. |
| Preparation tools | Existing host verification and read-only media creation facilities, guest unpacker and installer | Record exact identities and availability separately. Any missing bootstrap or verification dependency must be named and approved before acquisition. |

## Proposed wheel inventory

Use the dev interpreter and generated cutoff from build/versions.toml and uv.toml at the [designated base](plan-139-scope-and-worktree-decision.md#2-future-execution-checkout). pytest is not individually pinned there. These proposed filenames reflect [pytest release metadata](https://github.com/pytest-dev/pytest/blob/9.2.0/pyproject.toml) for Linux CPython 3.13 without extras. Windows and older-Python dependencies are excluded. Each link supplies the published wheel hash, distinct from the source archive hash.

| Wheel | Published SHA-256, pending local verification |
|---|---|
| [pytest-9.2.0-py3-none-any.whl](https://pypi.org/project/pytest/9.2.0/#files) | `07acdcf88ec174f907dc01af70bf52d49b014bbab03faeeade31c96b18c2e588` |
| [iniconfig-2.3.1-py3-none-any.whl](https://pypi.org/project/iniconfig/2.3.1/#files) | `9121e2c1fdb355232495be3194c8dfe87ccc2d5dee45947b78e68f499790d7a7` |
| [packaging-26.3-py3-none-any.whl](https://pypi.org/project/packaging/26.3/#files) | `d7193f7c8e4e93f444fde0262bf90af30e16fa0ad0ad44cb553c87339b23cd1c` |
| [pluggy-1.7.0-py3-none-any.whl](https://pypi.org/project/pluggy/1.7.0/#files) | `7dd7b0d8832ba3cb632c306926ded123429211b83641b35dc5c41ad2d34f9bec` |
| [pygments-2.21.0-py3-none-any.whl](https://pypi.org/project/Pygments/2.21.0/#files) | `2363c69b61c4a97c838da3b130dcd6468f4848992b21a82f2a63ec34377137d9` |

PyPI lists this Pygments wheel without an attestation. Record that limitation when deciding whether the published hash and source suffice. Never claim publisher attestation from a checksum alone. Require an offline, [hash-checked wheel-only install](https://pip.pypa.io/en/stable/topics/secure-installs/) with index access disabled. Stop on a missing dependency, unapproved version, yanked file, provenance conflict or resolution difference.

## Completion criteria for a later authorized phase

For each input retain exact upstream URL or local origin, filename, release, architecture, byte count, expected and observed SHA-256, trust evidence, verifier and UTC, dependency reason and disposition in one private manifest. Include inherited components and versions. Reconcile the entire set before building read-only installation media. Bind its contents and digest separately, verify again inside the guest under setup authority and detach all installation media before sealing the baseline. No online fallback or automatic substitution.

**Open before reliance.** The local image decision, authenticated ISO identity, exact runtime build, signed package closure, bootstrap availability and actual wheel verification remain unresolved. If closure cannot be established within the approved window, stop and report the missing items. Preserve [all boundaries](plan-139-tart-capability-decision.md#authority).
