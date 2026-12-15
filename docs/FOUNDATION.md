# Foundation engineering

Internal document revision: rev.2 | Last edited: 2026-12-15T09:06:05+00:00

I maintain a deliberately limited, read-only host-side tool while the actual Android OS remains unbuilt.

## Development commands

```sh
python3 -B cli/gc_mobile.py source-check
python3 -B cli/gc_mobile.py targets
python3 -B cli/gc_mobile.py preflight --workspace /existing/build-directory
python3 -B -m unittest discover -s tests -v
```

Preflight exits 2 when resources or tools fail; 1 on operational error. A passing preflight is not build-host qualification. Conservative local gates: Linux x86_64, 16 logical CPUs, 64 GiB RAM, 400 GiB free on the selected filesystem, KVM access, git and Repo. No installs, sync, flashing, signing, relocking or remote actions are implemented.

## Source and trust

Android 17 r1 is a candidate, not a current-security or production release selection. The tag object and peeled manifest commit were observed via git ls-remote. Before syncing, independently validate the tag provenance, full resolved manifest, latest supported patch baseline, toolchain and license obligations. LineageOS dre and hardened_malloc are reference-only exact commit observations; no code imported. The former's license is unresolved; the latter reports MIT at repository level, not a full file audit. Sources: https://source.android.com/docs/setup/start ; https://android.googlesource.com/platform/manifest/ ; https://github.com/LineageOS/android_device_oneplus_dre ; https://github.com/GrapheneOS/hardened_malloc .

## Device policy

Cuttlefish x86_64 first for development; eventual ARM64 physical device support is separate. dre experimental, Pixel reference unselected. All targets unqualified; no flash/relock allowed by this initial policy. Structural validation fails if these flags are changed without an explicit policy revision. A real release gate will additionally require signed evidence, hardware tests and approval. No Android framework, OS image, OTA, SDK or MIPS implementation yet.

## Threat boundaries

The tool reads local resource metrics and checked-in JSON only. No credential retrieval, network listener, subprocess execution of upstream code, or privileged access. Review CI and upstream inputs; do not treat structural validation as cryptographic verification. Device policy is a development contract, not a device-level enforcement mechanism.

## Profile contract
See [Profiles](PROFILES.md) for the catalog, offline plan validator and candidate AOSP overlay preview. The host model does not create or enforce Android profiles.
