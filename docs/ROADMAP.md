# Roadmap

Status: planning; implementation unverified | Internal document revision: rev.2 | Last edited: 2026-12-15T09:06:05+00:00
Repository: GoreeCloud/mobile-os/docs/ROADMAP.md | External document version: Not assigned

I will progress through evidence-based milestones; version labels are planned, not released.

| Milestone | Exit criteria |
| --- | --- |
| v0.1 Foundation | Pin source and qualify isolated build host; license audit, threat model and CI |
| v0.2 Virtual OS | Boot Cuttlefish; baseline Android functionality |
| v0.3 Physical bring-up | Experimental dre device matrix and recovery |
| v0.4 Mobile UI | SystemUI, Settings, Launcher, accessibility |
| v0.5 Security | OS-level permissions, isolation, hardening |
| v0.6 Interoperability | Six MIPS contracts, SDK, CLI/API/MCP and optional AI |
| v0.7 Distribution | Signed OTA, installer, backup and recovery |
| v0.8 Advanced features | Customization, performance, automation and continuity |
| v0.9 Qualification | Applicable CTS/VTS, hardware regression, security audit |
| v1.0 Stable | All applicable acceptance gates passed |

Anchor qualification is separate. Exact Android release and physical hardware support remain unverified. No release dates committed.

## Profiles delivery
I incorporate [GoreeCloud Profiles](PROFILES.md) into v0.1 policy foundation, v0.2 virtual boot, v0.3 hardware/resource tests, v0.4 native UI, v0.5 isolation and consent, v0.6 ecosystem interfaces, v0.7 recovery, v0.8 automation and v0.9 qualification. No runtime milestone completed by the host contract.
