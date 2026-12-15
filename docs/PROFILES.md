# GoreeCloud Profiles — development implementation contract

Internal document revision: rev.1 | Last edited: 2026-12-15T09:06:05+00:00
Authority: GoreeCloud founder | External document version: 1.0.0 specification | Format: UTF-8 Markdown
Repository: GoreeCloud/mobile-os/docs/PROFILES.md
Status: founder-approved scope; host-side contract implemented; Android runtime unverified.

I require one existing device user to be able to create and manage multiple related application environments, not additional full human user accounts. GoreeCloud Profiles is the visible interface; Secure Spaces owns platform isolation. Android internal IDs and profile groups remain security boundaries. Templates are distinct from security types. The primary environment is the existing parent, not a new secondary full user. Work uses managed profile provisioning and employer policy; Private uses the platform private profile and credential policy; ordinary additional profiles use a candidate custom type. I require repeatable templates and custom names, glyphs, colors, independent app data and accounts. Multiple managed or private instances are long-term qualification goals, not enabled by this baseline; business/development/custom duplicates are supported by the host plan.

## Platform contract

- Initial design target: ten total (one parent, nine related), future twenty-plus only with measured hardware and framework qualification. The aggregate capacity is distinct from per-type and Android global limits. Candidate overlay only declares the new custom type; no modifications to predefined managed/private types, migration, default restriction overrides or device enablement. Preserve existing user types, application compatibility and existing data through OTA.
- Modes: active (selected UI context), background, paused, locked. Selection is not a full-user switch or an authentication assertion. Lock and quiet-mode operations require actual Android credential, lifecycle and policy enforcement; the parent cannot be individually suspended. Do not infer lock from hidden icons. The runtime must enforce one selected context and honor profile availability independently of UI.
- Per-profile accounts, app data, files, contacts, calendars, sessions, permissions, Keystore and credential-encrypted storage; shared base OS/hardware and potentially package binaries. Profile-specific home layouts, widgets, themes, notifications, VPN and DNS/network policies require platform integration and compatibility testing. No independent app binary version guarantee.
- Native settings, Quick Settings, Launcher dynamic tabs, profile badges on duplicate package activities, profile-qualified stable identity, Recents and authorized lock-screen surfaces. Hide inaccessible/locked private entries and metadata from combined search, ranking, suggestions and notifications. Respect standalone Launcher host permissions; no visibility escalation. Existing combined personal/work ranking remains for eligible visible instances.
- Directed, category-specific explicit sharing, deny by default (clipboard, contacts, calendar, files, notifications, shortcuts, media, location and AI context), temporary grants, revocation and policy precedence. Managed administrator restrictions and protected private state cannot be overridden. No silent copying, automatic cloud disclosure, cross-profile app-data migration or sharing of credentials. Real permissions and user confirmation must be enforced at the authoritative platform boundary, not in the host-side validator.
- Context Engine may select/pause/lock eligible environments with explicit user authorization, scheduling, low-battery and approved network triggers; no automatic unlock or privacy escalation. Location automation opt-in. Rules must be reversible, auditable and safe offline.
- Provisioning, rename, disable, delete and recovery must distinguish profile from device user. Destructive profile removal needs exact scope, warning, recovery decision and actual deletion verification. Encrypted backup is per-profile and opt-in; credentials, hardware-bound keys, employer-managed/private data and restricted exports never assumed portable. Restore and rollback cannot cross identities or resurrect revoked permissions.
- Local core works offline without a cloud account. Optional Identity sessions, AI context/tools/memory, Drive/Documents, Tasks/Projects/Work/Family, Vault, Backup, Mesh, Mobile Commander and App Store adapters use verified scoped contracts and separate datasets; no fabricated service integrations. SDK/CLI/API/MCP access is least privilege with no generic privileged command passthrough. Native onboarding and Settings Support required.

## Development-only commands

```sh
python3 -B cli/profile_contract.py catalog
python3 -B cli/profile_contract.py validate-plan profiles/example-plan.json
python3 -B cli/profile_contract.py overlay-preview
python3 -B -m unittest discover -s tests -v
```

The commands validate local JSON and render a candidate XML to stdout. They never contact Android or create profiles, enforce credentials, alter provisioning, install an overlay or claim a qualified runtime. The example is synthetic. The custom type needs exact AOSP source review and changes in the competent platform services. Source references: https://source.android.com/docs/devices/admin/custom-user-types and https://source.android.com/docs/security/features/private-space .

## Qualification and release

Cuttlefish first; then independently qualified physical devices. Tests: three or more related profiles and repeatable custom templates; capacity/exhaustion/reboot; duplicate app identity and correct launch; lock and credential gating; cross-profile negative access to files/accounts/clipboard/intents/content providers/notifications/search/Keystore/AI; explicit sharing and revocation; managed policy precedence; no hidden private metadata; offline use; low-memory/battery/thermal behavior; OTA, backup/restore, interruption and exact-scope removal; CTS/VTS where applicable; accessibility, performance, signed artifacts and recovery. Tests must use synthetic data. No OS runtime acceptance yet.

All six MIPS applicable: native UI; Mesh scoped orchestration; Identity optional scoped authentication; Open Sync opt-in application state with conflict/restore; Wardveil security monitoring; GoreeShield privacy/consent. Each requires current protected-main source identity, exact consumed revision, verified contract and runtime evidence before Stable or Anchor. All incomplete. No promotion, flashing or relocking.

Rollback: revert candidate changes on a reviewed branch; no runtime migration until separately qualified. Existing foundation PR #1 and protected main remain unchanged.
