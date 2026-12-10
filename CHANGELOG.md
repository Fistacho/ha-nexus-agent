# Changelog

## 1.1.0

**Added**

- `entities_update_entity_name` can set an entity's voice aliases. The new
  optional `aliases` parameter replaces the whole alias list: `[]` removes
  every alias, and a `null` item stands for the entity's computed name
  (Home Assistant's default alias for a new entity), so `[null]` drops
  stale aliases but keeps the entity reachable by its name in Assist.
  `name` is now optional too; pass `name`, `aliases` or both. Only the
  fields you pass are sent to Home Assistant, and a call with neither is
  refused before anything reaches HA. Existing calls with `name` work
  as before. Blank aliases are rejected.
- The tool description now says that setting `name` clears the legacy
  compat name Home Assistant kept from before 2026, so the friendly name
  becomes the computed one, usually prefixed with the device name.

Still 354 tools across 32 domains.

## 1.0.1

**Fixed**

- MCP Registry listing: the registry refused the 1.0.0 publish (HTTP 400,
  "OCI packages must not have 'registryBaseUrl' field"). `server.json` now
  describes the image only by its canonical identifier
  (`ghcr.io/fistacho/nexus-agent:1.0.1`), without the `registryBaseUrl` and
  package-level `version` fields the registry rejects for OCI packages. A
  test pins those rules so the listing can't break the same way again.

Nothing else changed: the code in the 1.0.1 image is the same as in
1.0.0; only `server.json`, the version number and the docs differ. All
1.0.0 notes below apply, including its breaking changes.

## 1.0.0

First stable release and first listing in the MCP Registry. From 1.0.0 on,
tool names and parameters are a stable API: a change that breaks existing
calls needs a new major version (ADR-0009). The breaking changes below are
the last clean-up before that freeze. Still 354 tools across 32 domains.

**Breaking changes**

- **`?token=` authentication is gone.** `/mcp` accepts the API key only as an
  `Authorization: Bearer <API_KEY>` header. A request that still uses
  `?token=` gets `401` with a hint, and the query string can no longer
  override the header. Re-copy your client config from the Setup UI
  (**Open Web UI**) if it still has `?token=` in its URL. Codex CLI now has a
  header-based snippet too:
  `codex mcp add nexus --url http://<host>:7123/mcp --bearer-token-env-var NEXUS_API_KEY`
  (the key is read from the `NEXUS_API_KEY` environment variable). The
  add-on still masks a `token=` value in its access log.
- **The `Bearer` scheme is required.** A bare `Authorization: <API_KEY>`
  header (no scheme), which 0.x accepted on `/mcp`, now gets `401` with a
  hint. The scheme is case-insensitive (`bearer`, `BEARER` work). Same rule
  for the Setup UI and `/regenerate`.
- **Add-on options `port`, `git_versioning_auto` and `max_backups` are
  removed.** `port` has done nothing since 0.23.0 (the LAN port is set on
  the add-on's Network tab); the other two were never read. Nothing to do:
  Supervisor ignores the stored values with a warning in its log
  (`Option 'port' does not exist in the schema …`), and the add-on starts
  normally. Standalone, `-e NEXUS_PORT=…` is now honoured (the image used to
  overwrite it with 7123); `PORT` still works as a fallback.
- **`git_git_*` tools are renamed to `git_*`**: `git_init_config`,
  `git_status`, `git_commit_all`, `git_log`, `git_diff`,
  `git_rollback_file`, `git_rollback_to_commit`, `git_create_branch`,
  `git_checkout_branch`, `git_list_branches`. Parameters are unchanged;
  `git_safe_write_with_checkpoint` keeps its name. Update saved prompts or
  client-side tool allowlists that use the old names.
- **`search_search_*` tools are renamed the same way**:
  `search_search_entities` → `search_entities`, `search_search_devices` →
  `search_devices`, `search_search_areas` → `search_areas`. Parameters are
  unchanged. No tool name repeats its namespace any more (a test pins it).
- **Add-on options that run code are opt-in** (ADR-0008).
  `supervisor_set_addon_options` now reads the add-on's stored options first
  and refuses (`addon_exec_option_blocked`) to add, change or remove an
  option that runs code in that add-on: commands (`init_commands`),
  packages (`npm_packages`, `system_packages`, `python_packages`,
  `packages`), plugins, environment variables, SSH `authorized_keys` — on
  every add-on. Other options still change as long as those are sent back
  exactly as read. If the stored options can't be read, nothing is changed
  (`addon_options_unverifiable`). New add-on option
  **`addon_exec_options_enabled`** (default off; `NEXUS_ADDON_EXEC_OPTIONS_ENABLED`
  standalone) turns the check off. **Turning it on means full trust**: such
  code runs with that add-on's privileges, and an add-on with the
  Supervisor `manager` role can change nexus's own options.

**Security**

- The API key is compared in constant time (`secrets.compare_digest` on
  UTF-8 bytes) on `/mcp`, the Setup UI and `/regenerate`, instead of a
  plain string comparison. A header with non-ASCII bytes gets a clean `401`.

**Fixed**

- Docker image, standalone: `-e NEXUS_READ_ONLY=true`,
  `NEXUS_DISABLED_NAMESPACES`, `NEXUS_TOOL_MODE` and
  `NEXUS_NODERED_WRITE_ENABLED` were overwritten by the entrypoint, so
  read-only mode silently stayed off (349 tools visible instead of 169).
  They are honoured now; when both the `NEXUS_*` and the old unprefixed
  name are set, the safer value wins.
- Docker image, stdio: the entrypoint printed `Starting Nexus Agent…` on
  stdout before the first MCP message, which breaks stdio clients. Nothing
  but MCP messages goes to stdout now (CI checks this on the built image).
- The `Tool policy applied: read_only=… -> N/354 tools visible` line was
  never printed; it is now, on stderr, in every mode.
- The stdio and standalone HTTP startup messages no longer tell you to open
  the add-on's ingress panel, which doesn't exist outside the add-on.

**Added**

- `server.json` declares the optional `NEXUS_READ_ONLY` and
  `NEXUS_DISABLED_NAMESPACES` inputs for MCP Registry clients.
- The set of tools visible in read-only mode is pinned to a reviewed list
  (`tests/contract/read_only_tools.json`, 169 of 354), so a new read tool
  can't join it unnoticed.

**Docs**

- New README: shorter first screen, demo GIF, "What can you ask?",
  comparison with other Home Assistant MCP servers, Docker quick start
  (stdio and HTTP) and a read-only section. DOCS.md documents the
  standalone Docker/`uvx` path. CONTRIBUTING.md, issue forms and a pull
  request template.

## 0.29.0

**Added**

- `nodered` namespace (12 new tools; the 5 write tools only with the new
  add-on option `nodered_write_enabled`, see below) for the
  community **Node-RED** add-on (slug `*_nodered`). Nexus talks to
  Node-RED's Admin API on `127.0.0.1:46836`, the loopback address the add-on
  itself pins in its `config.js` (with `adminAuth` off — the add-on leaves
  login to Home Assistant's ingress and its own nginx). Nexus reaches it
  thanks to `host_network: true`, so no Home Assistant password and no
  new permission are needed. The Supervisor API is
  only used to find the add-on and check that it is started.
  - Read: `nodered_list_flows` (tabs and subflows with node counts and the
    deploy `rev`), `nodered_get_flow` (one tab with all its nodes),
    `nodered_search_nodes` (by type and/or name), `nodered_find_entity_usage`
    (which nodes and flows reference a Home Assistant entity — exact
    selector, template/function text, substring and regex selectors),
    `nodered_get_info` (Node-RED version, settings, run state, installed
    palette modules), `nodered_get_diagnostics` (Node-RED's diagnostics
    report), `nodered_list_backups`.
  - Write: `nodered_create_flow`, `nodered_update_flow` (replaces the
    flow's nodes; values hidden by the placeholder are restored from the
    current flow), `nodered_delete_flow`, `nodered_set_flow_enabled`,
    `nodered_restore_backup`. Each write first saves all flows to nexus's
    private `/data/nodered_backups/` (newest 30 kept) and then deploys the
    whole configuration with the `rev` it read, so Node-RED refuses the
    write (`rev_conflict`) when someone deployed in the meantime; an
    optional `expected_rev` checks against the `rev` you read earlier. Only
    changed flows restart. A failed backup stops the write.
  - Safety checks before anything is deployed: node types must be installed
    in Node-RED (an unknown type would stop every flow), node ids must not
    clash with other flows, and a new node must not contain the redaction
    placeholder. All five write tools are destructive, so `read_only`
    mode hides them too. `nodered_restore_backup` also checks the backup's
    node types and that it was taken from this add-on.
  - New add-on option **`nodered_write_enabled`** (default off, ADR-0007):
    until it is on, the five write tools are hidden and refused like in
    `read_only`. **Turning it on means full trust**: a deployed flow runs
    any code inside the Node-RED add-on, which holds a Supervisor token
    with the `manager` role (it can change nexus's own options, e.g. lift
    `read_only`) and can read Node-RED's stored node secrets
    (`credential_secret`, `flows_cred.json`). Reading flows works either way.
  - Secrets: Node-RED never returns node credentials. Every answer
    replaces with the placeholder: fields whose key looks secret, env and
    HTTP header values whose name looks secret or is `Authorization`,
    `Bearer`/`Basic` values, `user:pass@` URLs, and whole JSON strings
    holding any of these (header names `keyType`/`keyValue` stay visible).
    `nodered_update_flow` refuses (`secret_redirect_blocked`) to change the
    type of a node whose hidden values it restores, or the `host`/`url`/
    `broker`/`port`/`server`/`proxy` of a node with hidden values or stored
    credentials, unless the secret is given explicitly; a node with stored
    credentials cannot change its type. A destination chosen at runtime
    (`msg.url`, function code) is out of reach of this check. Secrets typed into
    function code or free text are not detected.
  - `nodered_find_entity_usage` skips selector regexes over 200 characters
    or with nested quantifiers (`skipped_patterns`); the `nodes` argument
    is limited to 4 MiB of JSON.
- `neonplan` namespace (11 new tools, 32 namespaces) for
  the HACS integration **NeonPlan 3D** (`neonplan3d`, built against 3.0.6):
  the AI can read, check and edit the 3D house plan through Home
  Assistant's WebSocket API. No add-on option or permission is needed;
  saving needs an admin token, as in the NeonPlan editor.
  - Read: `neonplan_get_status` (installed/loaded, version, whether a
    license is active, packs, plans, open NeonPlan screens),
    `neonplan_list_plans`, `neonplan_get_plan` (whole building or a summary
    of floors, rooms with `area_id`, openings and bound entities),
    `neonplan_validate_plan`, `neonplan_list_restore_points`,
    `neonplan_suggest_bindings` (which entities of a room's area fit which
    plan field: blinds, contacts, lights, climate sensors, TV, vacuum,
    cameras, locks — a proposal, nothing is written).
  - `neonplan_validate_plan` checks what NeonPlan's server does not: the
    structure its schema requires, duplicate ids, an opening's `room_id`,
    `edge` and position on its wall, entity fields, items outside every
    room, and against the live Home Assistant every `area_id` and entity
    id. It warns about `null` entity fields that NeonPlan binds
    automatically from the area.
  - Write (destructive, hidden in `read_only` mode): `neonplan_save_plan`
    (whole building), `neonplan_patch_plan` (JSON Patch operations — the
    usual way to edit; an operation on path `""`, the whole plan, needs
    `overwrite=true` like `save_plan`), `neonplan_create_restore_point`,
    `neonplan_restore_restore_point`, `neonplan_upload_background_image`
    (png/jpeg/webp from `/config` or base64, up to the 8 MiB limit; the
    integration deletes an image no plan references at its next start).
  - NeonPlan's own save replaces the whole plan and has no conflict check.
    Saves through nexus therefore validate first (errors block), refuse to
    replace a plan with floors unless `overwrite=true`, check an optional
    `expected_revision`, take a restore point, check the revision again
    right before saving, and read the plan back. An editor left open with
    unsaved changes can still overwrite a save: `neonplan_get_status` lists
    the open screens.
  - Without the integration every tool answers `neonplan_not_installed`.
    On a version other than 3.0.x reads add a warning and writes are
    refused (`neonplan_version_unsupported`) unless `force=true`.

- `entities_remove_entity` (1 new tool, 354 in total) — removes an
  entity's entry from the entity registry (`config/entity_registry/remove`).
  An entity its integration still provides (a state that is not a restored
  placeholder) is refused with `entity_still_provided` unless `force=true`,
  because the integration would re-create the entry at its next reload.

**Changed**

- `devices_remove_device` now removes the whole device
  (`config/device_registry/remove`, Home Assistant 2026.x), not only its
  link to one config entry as the description used to say. In practice the
  old command (`config_entries/remove_device`) does not exist in Home
  Assistant 2026.11, so the tool never worked there. It checks first that
  the device belongs to `config_entry_id`, falls back to
  `config/device_registry/remove_config_entry` on an older Home Assistant,
  and returns `{"removed": true, ...}` or `device_not_found` /
  `config_entry_not_in_device` / `ws_error`.

**Fixed**

- `history_get_state_history` and `history_get_logbook` with `hours` above
  24 returned only the first day: without `end_time` Home Assistant ends
  the window one day after its start. Both now send `end_time` = now.
- `areas_delete_area` deleted the area but then failed with
  "structured_content must be a dict or None. Got str: 'success'": Home
  Assistant answers that command with the plain string `"success"`. It now
  returns `{"deleted": true, "area_id"}`.
- The same kind of failure after the work was done, found by a new
  contract test: `blueprints_delete_blueprint`, `voice_delete_pipeline` and
  `voice_set_preferred_pipeline` (Home Assistant answers with no payload,
  which the MCP client rejected as missing structured output), and
  `system_restart_ha`, `system_stop_ha`, `system_create_backup` and
  `themes_set_active_theme` (a service call answers a list of changed
  states). They now return `{"deleted": true, ...}`,
  `{"preferred_pipeline"}` or `{"service", "changed_states"}`.
- New test `tests/test_tool_output_shapes.py`: every tool declared to
  return an object may pass a Home Assistant answer through unchanged only
  when that answer is known to be an object.

## 0.28.1

**Fixed**

- `hacs_*` tools on Home Assistant 2026.11+. HA 2026.11 builds HACS into
  core as the **Marketplace** and the `hacs/*` WebSocket commands are gone:
  live on HA 2026.11.0 `hacs_list_hacs_critical_updates` answered
  `WS error: {'code': 'unknown_command'}`, and so did every other `hacs_*`
  tool. Each tool now sends the Marketplace command first
  (`marketplace/repositories/list`, `marketplace/repository/info`,
  `marketplace/repository/install`, `marketplace/repository/uninstall`,
  `marketplace/repository/refresh`, `marketplace/repositories/add`) and
  falls back to the `hacs/*` command only when HA answers
  `unknown_command`, so HA before 2026.11 with HACS keeps working. Tool
  names and parameters are unchanged.
- Marketplace errors come back as `{"error", "code", "backend", "hint"}`
  instead of a raw WebSocket error. Until the Marketplace's first-run
  warning is accepted (per user: the one that owns nexus's token),
  installs, updates and new custom repositories answer
  `warning_not_accepted` with the hint to open Settings → Marketplace and
  accept it. Nexus never accepts it for you.
- Add-on mode: nexus reaches HA through the Supervisor proxy as the
  Supervisor system user, not as the owner, and the Marketplace keeps the
  warning acceptance per user. That user cannot accept it in the UI, so
  install, update and add custom repository through nexus answer
  `warning_not_accepted` even after the owner accepted it. The hint says so
  and names what works: doing it in Settings → Marketplace or Settings →
  Updates, or, for an installed repository, an automation that runs
  `update.install` on its `update.*` entity (automations run without a
  user, so the owner's acceptance counts). Nexus prepares or runs such an
  automation only when the owner explicitly asks for it, never on its own
  after a `warning_not_accepted` answer. Listing and reading work.
  Standalone nexus with a user's token is not affected. Adding a custom repository
  also needs a GitHub account connected to the Marketplace
  (`github_not_connected`). A repository that replaces a built-in
  integration (`replaces_built_in`) has to be installed from the UI. When
  neither the Marketplace nor HACS answers, the tools say so instead of
  returning `unknown_command`.
- `hacs_install_hacs_repository`, `hacs_uninstall_hacs_repository`,
  `hacs_update_hacs_repository` and `hacs_add_custom_repository` return
  `{"status": "ok", "backend": "marketplace"|"hacs"}` on success, on both
  backends. The Marketplace answers these commands with `result: null`, and
  a bare `null` made the MCP call fail output validation ("Invalid
  structured content") after HA had already done the work. With HACS they
  used to return `{}`.
- A timeout or connection error is no longer reported as a rejection by
  the Marketplace: `code` is null, `backend` is null unless already
  established, and the hint says to check the repository with
  `hacs_get_hacs_repository` before retrying (an install may still be
  running in HA). A probe that gets no answer is never re-sent as a
  `hacs/*` command.
- `hacs_install_hacs_repository` and `hacs_update_hacs_repository` wait up
  to 120 s for the install to finish (both backends) instead of the 10 s
  every other WebSocket command gets. HA answers an install only after the
  download (up to 100 MB in the Marketplace) is written and the integration
  reloaded, so with 10 s they would usually have reported "No answer"
  while HA was still installing. `hacs_uninstall_hacs_repository` gets the
  same 120 s: with GitHub connected the Marketplace first re-fetches the
  repository. Other `hacs_*` commands keep 10 s. An MCP client with a
  shorter timeout of its own may still give up first; the tool
  descriptions say to check with `hacs_get_hacs_repository` then.
- Only connection, timeout and protocol failures (`RuntimeError`,
  `OSError`, websockets errors, a bad JSON frame) are reported as "No
  answer from Home Assistant". Other exceptions, i.e. bugs in nexus, are
  no longer hidden behind that message.

**Changed**

- `ha_client`: a failed WebSocket command raises `HAWebSocketError`, a
  `RuntimeError` subclass carrying HA's error `code` and `message`. The
  message text is unchanged.
- `ha_client._ws_call_timeout(msg_type, timeout, /, **fields)` — `_ws_call`
  with its own time bound; `timeout` is positional-only, so a command field
  of that name still reaches HA.
- `dashboards_add_dashboard_resource` description: Marketplace resources
  live under `/local/community/` (`/hacsfiles/` was HACS).

## 0.28.0

**Added**

- `areas_update_area` (1 new tool, 330 in total) — renames an area (room)
  or changes its icon, floor or voice aliases through HA's area registry.
  Only the fields you pass are sent, so everything else keeps its current
  value. The area_id does not change, so devices and entities assigned to
  the area stay assigned. Calling it with no field to change is rejected
  before anything reaches Home Assistant. The icon and floor cannot be
  cleared with this tool.

**Changed**

- `areas_create_area` "Not for" now points to `areas_update_area` instead
  of saying that areas cannot be updated.

## 0.27.0

**Added**

- Filter-list management in the `adguard` namespace (3 new tools, 329 in
  total):
  - `adguard_add_filter` — adds a blocklist or allowlist by `https://` URL
    and waits up to 180 s while AdGuard downloads and parses it. HA's
    `adguard.add_url` service gives up after 10 s, so large lists (for
    example a 12 MB / 560k-rule list) were never added. A URL that is
    already on either list returns `already_exists` without touching
    AdGuard. `http://` URLs, local file paths and URLs with credentials are
    rejected.
  - `adguard_remove_filter` — removes one list by its exact URL; an unknown
    URL returns `not_found` (AdGuard itself would answer OK and do nothing).
  - `adguard_set_filter_enabled` — turns one list on or off, keeping its
    name and URL; enabling also waits up to 180 s for the download.
  - All three return the list after the change and the sum of rules in the
    enabled lists. They are write tools, so `read_only` mode hides them.

**Changed**

- `adguard_set_dns_config` "Not for" now points to the new filter tools
  instead of HA's `adguard` services.

## 0.26.0

**Added**

- New `adguard` namespace (3 tools) for the AdGuard Home add-on
  (`hassio-addons`, slug `*_adguard`). HA's own `adguard` integration only
  offers filter-list services and switches; these tools reach the DNS
  settings too:
  - `adguard_get_config` — status, DNS settings (`dns_info`), filter lists
    (custom rules as a count plus the first 20), safe search, access lists
    and dhcp on/off + interface (no leases or MAC addresses).
  - `adguard_set_dns_config` — partial update of an allowlist of DNS fields
    (upstream/fallback/bootstrap/PTR resolvers, upstream mode, rate limit,
    cache, `dnssec_enabled`, blocking mode, upstream timeout). Any other key
    is rejected. When resolvers change, AdGuard's own upstream test runs
    first and nothing is written unless every server answers `OK`. Returns
    the settings before and after the write.
  - `adguard_check_host` — whether a domain is filtered, and by which rule
    and list.
- How it connects: the AdGuard add-on serves its API on
  `127.0.0.1:45158` (host network), the same address HA Core's `adguard`
  integration uses. nexus already runs with `host_network: true`
  (ADR-0004), so this needs no new add-on permission or role. The
  Supervisor is only asked where the add-on is and whether it is running.

## 0.25.1

**Fixed**

- HACS write tools (`hacs_update_hacs_repository`, `hacs_install_hacs_repository`,
  `hacs_uninstall_hacs_repository`, `hacs_add_custom_repository`) were sending
  WebSocket commands HACS doesn't implement (`hacs/repository/install`,
  `hacs/repository/update`, `hacs/repository/uninstall` — all answered
  `{"code": "unknown_command"}` when called live against HA 2026.9.3). They now
  use HACS's real API: `hacs/repository/download` (install and update — HACS
  has no separate command for either), `hacs/repository/remove`, and
  `hacs/repositories/add` for custom repositories. `hacs_get_hacs_repository`
  now sends the `repository_id` field `hacs/repository/info` actually expects
  instead of `repository`. Update is now `hacs/repository/refresh` (re-fetch)
  followed by `hacs/repository/info` (read `available_version`) and
  `hacs/repository/download` with that version. Tool names and parameters are
  unchanged.

## 0.25.0

**Added**

- Pre-built, cosign-signed OCI image on ghcr.io (ADR-0005) — `config.yaml`
  now declares `image: "ghcr.io/fistacho/nexus-agent"` (single multi-arch
  manifest tag, no `{arch}` placeholder), so Supervisor pulls the add-on
  instead of building it locally. `.github/workflows/publish-image.yml`
  builds, pushes and cosign-signs both the per-arch source images
  (`{arch}-nexus-agent`) and the combined manifest on every `vX.Y.Z` tag,
  then verifies every one of them is actually pullable before the run is
  allowed to go green. See [Docker Image](README.md#docker-image) for the
  `docker run`/`cosign verify` commands.
- `server.json` — an MCP Registry server descriptor (schema-validated by
  `.github/workflows/mcp-registry.yml` on every tagged release from day
  one; actual publication to the registry is deliberately held back until
  nexus 1.0.0, since the registry itself is still in preview). Its OCI
  package declares the same ghcr.io image and tag as `config.yaml`.
- `DOCS.md` — full operational reference (add-on options, security posture,
  ESPHome) split out of README so the README itself stays focused on
  getting started.
- `apparmor.txt.draft` — a draft AppArmor profile for the add-on; not yet
  active (no `apparmor: true` in `config.yaml`), kept as a draft until it's
  been exercised against a real install.
- A literal `LABEL io.modelcontextprotocol.server.name` in the Dockerfile —
  the MCP Registry's ownership-verification mechanism for the pushed image,
  matching `server.json`'s own `name`.

**Changed**

- `services_call_service` gains a `confirm` parameter (default `False`,
  ADR-0006): required to actually run one of eight guarded HA/Supervisor
  services — `homeassistant.restart`/`stop`, `hassio.host_reboot`/
  `host_shutdown`/`restore_full`/`restore_partial`, `update.install`,
  `group.remove` — closing the gap where a model told
  `confirmation_required` by a dedicated tool (e.g. `system_restart_ha`)
  could simply reach the same effect through the generic dispatcher
  instead. Without `confirm=True`, the call performs no I/O and returns a
  confirmation prompt naming the dedicated tool to prefer, when one exists.
  Ignored for every other service.
- `ws_call_service` now outright refuses those same eight guarded services
  (`{"error": "guarded_service_refused", ..., "use": "services_call_service"}`)
  instead of accepting `confirm` itself — none of them return a response
  payload under `return_response=True` anyway (HA's own `ServiceRegistry`
  rejects that combination before the handler runs).
- `domain`/`service` in `services_call_service` and `ws_call_service` must
  now match `[A-Za-z0-9_]+` — refused with `{"error":
  "invalid_service_name"}` and zero I/O otherwise. Closes a case-folding/
  path-injection gap (ADR-0006 F2–F4) where `"HASSIO"`/`"ADDON_STOP"`, or a
  `service` value containing `?`, `#` or a `..` segment, could reach a
  different Supervisor operation than nexus's own `self_protection` guard
  was comparing against.
- `areas_control_area`'s `action` is now restricted to `turn_on`/
  `turn_off`/`toggle` (previously passed through unchecked) and
  `services_send_notification`'s dotted `target` must now name the
  `notify` domain — both were side doors that could reach an arbitrary
  `domain.service` call under cover of a narrower-looking tool (ADR-0006
  D6).
- **Breaking:** the add-on now ships as a pre-built image for `aarch64` and
  `amd64` only. `armhf`/`armv7`/`i386` have no supported, CI-buildable path
  to a signed image (the build tooling used for ghcr.io only has native
  runners for the two architectures above) — users on those architectures
  keep working on 0.24.x, which still builds locally via the Dockerfile,
  but cannot update past it.

**Security**

- Every path segment `ha_client.py` splices into an HA REST URL from a
  caller-supplied value (`entity_id`, automation/script config IDs, event
  types, history/logbook timestamps) is now validated or percent-encoded
  before the request is built — `entity_id` against HA Core's own
  `valid_entity_id` pattern, everything else against a generic
  disallow-list (`/`, `\`, `?`, `#`, literal `..`, checked both raw and
  percent-decoded once). Same treatment for the add-on/backup `slug`
  argument on all 12 `supervisor_*` tools that take one, checked before
  `self_protection`/`confirm`. Closes the same class of bug as the
  `services_call_service` name-validation fix below (a value containing
  `?`, `#` or `..` could otherwise resolve to a different endpoint than the
  one named).
- `self_protection.blocked_hassio_service_call` now compares `domain`/
  `service` case-insensitively, closing the self-protection bypass where
  `"HASSIO"`/`"ADDON_STOP"` reached the same Supervisor operation as
  `"hassio"`/`"addon_stop"` without tripping the guard.
- The add-on's HTTP transport now validates the `Origin` header on every
  request per the MCP spec's Streamable HTTP security requirements: an
  Origin that doesn't match nexus's own known LAN origins (or the
  operator's `NEXUS_ALLOWED_ORIGINS` allow-list) gets `403 Forbidden`, as
  does a missing-but-`null` or repeated Origin header. A request with no
  Origin header at all is allowed (most non-browser MCP clients never send
  one), and both HA's ingress proxy and `GET /health` are exempt (ingress
  is already a trusted, peer-verified channel; `/health` is the Supervisor
  watchdog's unauthenticated probe).

**Fixed**

- `run.sh`'s standalone mode (no Supervisor, e.g. the ghcr.io image run via
  plain `docker run`) now honors a caller-supplied `-e HA_URL`/
  `-e HA_CONFIG_PATH` instead of silently discarding them — every release
  through 0.24.0 unconditionally forced `HA_URL=http://supervisor/core`
  regardless of mode.
- Several WebSocket-level ESPHome Device Builder tests that drove a real
  local `websockets.serve` server against the client on a worker thread
  (a source of intermittent CI flakiness) now run against an in-process
  fake connection instead, for every case that doesn't specifically need
  real concurrent client/server behaviour (a genuine timeout, an actual
  TCP refusal).

## 0.24.0

**Added**

- Optional `tool_mode` add-on option (`full` default, `search`; env
  `NEXUS_TOOL_MODE`) — ADR-0003 P3. `search` replaces `tools/list` with
  `discover`'s three lookup tools (`discover_tool_search`,
  `discover_get_tool_doc`, `discover_list_namespaces`) plus one call-by-name
  proxy per ADR-0002 annotation class (`discover_call_read_tool` /
  `_write_tool` / `_destructive_tool`) — a much smaller catalogue for
  context-constrained clients. Every hidden tool still works if called
  directly by name, and stays subject to `read_only`/`disabled_namespaces`
  exactly as in `full` mode. `discover` can no longer be listed in
  `disabled_namespaces` while `tool_mode=search` — the add-on refuses to
  start rather than leave `tools/list` empty. Requires a restart to take
  effect.
- `discover_tool_search`/`discover_get_tool_doc` now also return an
  `"access"` field (`"read"`/`"write"`/`"destructive"`, from the tool's own
  MCP annotations) alongside the existing fields.

**Security**

- `supervisor_get_addon` now redacts secrets in `options` instead of
  returning them in full to any caller with the `manager` `hassio_role`
  (nexus's own): schema-declared `password`-typed fields, a key-name
  heuristic (`password`/`passwd`/`pass`/`pwd`/`secret`/`token`/`api_key`/
  `credential`/`private`/`key` — plural forms included, e.g. `credentials`,
  `secrets`, `tokens`, `passwords`, `api_keys` — exact-token matched so
  `passenger`/`bypass_cache` are not flagged), and an in-value scan for URLs
  with inline credentials. Redacted fields are listed in a new
  `redacted_fields: [{"path", "reason"}]` on the result.
- `supervisor_set_addon_options` preserves previously-stored secrets when
  the caller echoes the `**REDACTED**` placeholder back for a field, via a
  read-modify-write round trip; a placeholder inside a list whose length no
  longer matches the stored list is refused outright rather than guessed,
  and a subsequent Supervisor error's `detail` is sanitized once any
  placeholder was resolved this way (Supervisor can otherwise echo the
  just-restored secret straight back in a rejected payload's `detail`).
- Self-protection of the add-on (`self_protection.py`, ADR-0004 D-2):
  `supervisor_set_addon_options`, `supervisor_uninstall_addon` and
  `supervisor_stop_addon` refuse to target nexus's own add-on (fail-closed,
  by the real slug resolved at startup, or the literal `"self"` alias
  Supervisor itself resolves to the calling add-on). The same guard blocks
  `hassio.addon_stop`/`app_stop`/`addon_stdin`/`app_stdin` in
  `services_call_service` and `ws_call_service`, which reach the identical
  Supervisor operations without ever calling `tools/supervisor.py`.
  `supervisor_restart_addon` (and `hassio.addon_restart`/`app_restart`) stay
  unblocked — restarting nexus with unchanged options is not privilege
  escalation. This guard only covers *direct* invocation; a script,
  automation, YAML file, blueprint or Jinja template that reaches the same
  `hassio.*` service indirectly through HA Core's own engine is an accepted
  residual risk (owner sign-off 2026-09-27) — the actual security boundary
  is the add-on's own `read_only`/`disabled_namespaces` options, which none
  of those indirect paths can change. See ADR-0004 "Zaakceptowane ryzyko
  szczątkowe (0.24.0)".

**Fixed**

- `websockets.connect(...)`'s default 10s `close_timeout` no longer adds an
  extra ~10s on top of a WebSocket call's own timeout when the peer never
  completes the closing handshake — both `ha_client.py` and
  `tools/websocket.py` now cap it at 1s.
- The HA WebSocket auth handshake (`auth_required` -> `auth` -> `auth_ok`)
  in `ha_client.py` is now bounded by the same deadline as the rest of the
  call, instead of blocking forever against a peer that never completes it.
- stdio mode no longer writes its startup log lines to stdout — only valid
  MCP JSON-RPC messages belong there per the MCP transports spec; nexus's
  own startup lines now go to stderr, same as its existing startup-abort
  messages.

**Changed**

- E2E (`e2e.yml`) is now a required status check, promoted out of
  "informational" after being observed green for several releases in a row.
- `hacs.json` removed. Nexus is not, and was never validly, a HACS
  integration (no `custom_components/`, would not pass HACS's "one
  integration per repository" validation) — see ADR-0005: the add-on
  channel plus a future OCI image and MCP Registry entry replace the
  previously assumed HACS channel.

**Internal**

- CI's test job now runs under `pytest-xdist` (`-n auto`); `tests/
  test_ws_timeouts.py` marks its real-socket cases `slow` so the fast dev
  loop can exclude them.

## 0.23.0

**Changed (important for operators)**

- **The add-on now uses `host_network: true`** (ADR-0004). ESPHome
  compile/validate/OTA upload only work through the Device Builder add-on's
  trusted-peer ingress site, reachable at `127.0.0.1:<its ingress_port>` — the
  same path Home Assistant Core itself uses — and that address is only
  reachable this way when nexus shares the host's network namespace.
  Consequence: the add-on's security rating drops by one point, and Docker no
  longer maps `ports:` from `config.yaml` — nexus now reconstructs the Network
  tab's LAN-port semantics itself at startup (default `0.0.0.0:7123`; pick a
  different port in the Network tab and nexus opens the LAN on that port
  instead, ingress stays fixed at 7123 either way; disable the port there and
  only ingress remains reachable, with no LAN socket at all). The `port`
  option itself is unchanged and still scheduled for removal in 1.0.0 — do not
  work around any of this by editing it.
- The ESPHome Device Builder's ingress URL is now discovered automatically
  through the Supervisor (`ingress_port`) instead of a fixed guess. The
  previous default `ESPHOME_DASHBOARD_URL=http://homeassistant.local:6052` has
  been removed — standalone (non-add-on) installs must now set it explicitly
  for `esphome_*` compile/validate/upload tools to work.
- `esphome_*` tools now return stable error codes instead of ad-hoc messages:
  `esphome_not_configured`, `esphome_unreachable`, `esphome_auth_required`,
  `esphome_protocol_error`, `esphome_command_failed`, `esphome_unsupported_option`,
  `timeout`. `esphome_unreachable`/`esphome_auth_required` now carry a
  `diagnosis` block (mode, dashboard URL, slug, advice) instead of leaving the
  caller to guess what to check next.
- `esphome_upload_device` now requires `confirm=True` (new `confirm` parameter,
  default `false`) — OTA-flashing a device is not undoable the way a config
  edit is. Without it, the tool performs no I/O and returns
  `{"error": "confirmation_required", "message", "action"}`.
- `esphome_compile_device(only_generate=True)` now returns
  `{"error": "esphome_unsupported_option", ...}` instead of silently compiling
  anyway — the Device Builder's ingress site has no equivalent of ESPHome
  CLI's `--only-generate`.
- A compile/upload call that times out now returns
  `job_may_still_be_running: true` — the underlying ESPHome job is not
  cancelled by the timeout, so retrying blind can race a job already running;
  check `esphome_get_addon_logs` first.

**Added**

- `esphome_write_config` now returns `warning` + `external_sources` when the
  written config references remote `external_components`/`packages` — those
  are fetched and executed at compile time, so review them before calling
  `esphome_compile_device`.

**Security**

- New SSRF guard on `card_builder_upload_image_from_url`: resolves the target
  hostname once, rejects loopback/link-local/unspecified/multicast/reserved
  destinations, and connects to the resolved IP literal (not the hostname
  again) on every redirect hop, closing the DNS-rebinding window. Relevant
  because under `host_network`, a request to loopback from this add-on now
  has the same peer identity Home Assistant Core has — exactly what some
  ingress-fronted add-ons (e.g. the Device Builder) trust without
  authentication.
- `esphome_*` tools refuse to read or write `secrets.yaml`/`secrets` as a
  device name — ESPHome's per-device secrets file is not a device.
- In add-on mode nexus no longer trusts the loopback peer or the
  `host_network` bridge gateway (`172.30.32.1`) as if it were Supervisor's
  ingress proxy: `/mcp` still requires the API key, and the Setup UI still
  only unlocks over genuine ingress (verified peer IP + `X-Ingress-Path`) or
  a valid `Authorization: Bearer` token.

**Internal**

- New `esphome_dashboard.py` (Device Builder ingress client) and
  `addon_network.py` (`ListenPlan` — reconstructs the Network tab's LAN-port
  semantics from the Supervisor's own add-on info under `host_network`), plus
  their test suites.
- ADR-0003 P3 (tool-search mode) is reserved for 0.24.0, not this release —
  `policy.py`'s `tool_mode` stays fixed at `"full"`.

## 0.22.2

**Fixed**

- `esphome_ping_dashboard` reported `port_6052_mapped: true` (and advised checking
  the firewall) when the Supervisor's add-on info returned `"network": {"6052/tcp":
  null}` — port 6052 declared but not published. The check now only counts the port
  as mapped when its value is an `int`, and when it isn't (ingress-only), the advice
  points at publishing port 6052 in the add-on's own Network settings with
  authentication enabled. Found on a live HA instance, 2026-09-27.

## 0.22.1

Includes everything in 0.22.0 below — 0.22.0 was never installable under the real
Supervisor (see Fixed) and should not be used; upgrade straight to 0.22.1.

**Fixed**

- **Add-on image failed to build under the Supervisor** (`update.install` /
  `Error updating Nexus Agent: An unknown error occurred while trying to build the
  image for app <slug>`). Root cause, confirmed against `home-assistant/supervisor`
  tag `2026.09.2` (`supervisor/apps/validate.py`): a `build_from:` value must contain
  a `namespace/repository` split (`RE_DOCKER_IMAGE_BUILD`) to pass Supervisor's own
  schema — a bare official-image reference like `python:3.12-alpine` (no namespace,
  even though `docker pull`/`FROM` accept it directly) fails that check. 0.22.0's new
  `build.yaml` used exactly that bare form; Supervisor silently substituted its own
  fallback (`ghcr.io/home-assistant/base:latest`, an image with no Python and no
  `apk`) for every architecture instead of raising, and the resulting `docker build`
  failed several layers away from anything visible in the add-on's own config.
  Reverted to what every release through 0.21.0 shipped and verified working: the
  Dockerfile's `FROM` is a literal `python:3.12-alpine` again (no `ARG BUILD_FROM`),
  and `build.yaml` is removed — Supervisor's own `AppBuild.create()` already
  recommends exactly that ("uses build.yaml which is deprecated. Move build
  parameters into the Dockerfile directly"), and this add-on needs no
  per-architecture build difference in the first place. `tests/test_build_image_consistency.py`
  now guards both the literal `FROM` and the absence of `build.yaml`, and reproduces
  the Supervisor regex directly so a future bare-image regression fails locally
  instead of only on a live instance. The CI build-smoke job no longer feeds a
  `--build-arg BUILD_FROM=...` the real Supervisor never receives, which is why it
  had passed despite this regression.

## 0.22.0

**Added**

- New add-on options `read_only` and `disabled_namespaces` (ADR-0003 P1/P2), enforced
  server-side through FastMCP's own Visibility mechanism: a hidden tool is refused at
  `tools/call`, not merely omitted from `tools/list`. `read_only` hides and blocks every
  tool whose annotations don't declare `readOnlyHint=True` — today 169 of 323 tools, 154
  stay visible — and hides all MCP prompts (they carry no annotations, so there's no way
  to prove one only ever reads). `disabled_namespaces` hides and blocks every tool/prompt
  under a given namespace prefix (e.g. `["supervisor", "git"]`). Both are read once at
  startup; a malformed value (unknown namespace, non-boolean `read_only`) stops the
  add-on from starting instead of silently applying a narrower or wider policy than
  configured. Standalone (non-add-on) equivalents: `NEXUS_READ_ONLY` /
  `NEXUS_DISABLED_NAMESPACES`.
- `expected_config_hash` / `config_hash` on the dashboard section tools
  (`dashboards_get_view_sections`, `_add_card_to_section`, `_update_card_in_section`,
  `_remove_card_from_section`, `_add_section_to_view`): optimistic concurrency for the
  whole dashboard, since `card_index`/`section_index` are positions, not stable ids.
  Pass the `config_hash` from a read back as `expected_config_hash` on the next write;
  a stale hash returns `{"error": "config_changed", ...}` and saves nothing instead of
  editing the wrong card. Omitting it keeps today's behaviour.
- `timeout` (1–300 s) on `ws_get_states` and `ws_call_service`, alongside the existing
  `ws_render_template` / `ws_listen_state_changes` / `ws_listen_events` /
  `ws_subscribe_trigger`, which now enforce the same 1–300 s bounds.

**Changed**

- `supervisor_delete_backup` and `files_delete_config_file` now require `confirm=True`:
  the first call without it does no I/O at all and returns
  `{"error": "confirmation_required", "message", "action"}` instead of deleting
  immediately. Both are one-shot, unrecoverable operations (a backup is itself the undo
  mechanism for everything else in this add-on; a config file has no trash) that
  previously had no safety net.
- `automations_delete_scene`'s refusal without `confirm=True` now uses the same
  `{"error": "confirmation_required", "message", "action"}` shape as every other
  `confirm`-gated tool, instead of its own `{"error": "set confirm=True to delete", ...}`.
- `GET /health` now returns only `{"status": "ok"}`. It previously also returned `ha_url`
  and the live tool count — addon-internal facts that leaked to any unauthenticated
  caller on the LAN, since the Supervisor watchdog only needs a 200. Those, plus the new
  `read_only`/`disabled_namespaces` policy, now show only on the ingress-gated Setup UI
  page.
- `build.yaml`'s `build_from:` map now names `python:3.12-alpine` explicitly for all 5
  architectures, matching what `Dockerfile` actually built from all along (it hardcoded
  `FROM python:3.12-alpine`, making the previous `ghcr.io/home-assistant/<arch>-base-python`
  entries dead). The Dockerfile now uses `ARG BUILD_FROM` / `FROM ${BUILD_FROM}` fed by
  build.yaml, so the two files can no longer silently disagree. The image that ships to
  users is unchanged.

**Fixed**

- The WebSocket `auth_required` → `auth` → `auth_ok` handshake in `tools/websocket.py`
  now honours the caller's `timeout` — previously an add-on/HA instance that sent
  `auth_required` and then never answered left the call blocked indefinitely, with no
  way to bound it.
- `esphome_clean_mqtt` now clears retained MQTT discovery topics through HA's own `mqtt`
  integration (`mqtt/device/debug_info` plus an empty retained `mqtt.publish`) instead of
  the ESPHome dashboard, which has no equivalent command.
- `esphome_list_devices` / `esphome_get_device_entities` no longer rely on a
  `binary_sensor.*_api_connection_status` entity that isn't guaranteed to exist. Connected
  status now comes from whether any of a device's own registered entities report a state
  other than `"unavailable"` (ESPHome entities share one per-config-entry availability
  flag), and entity matching uses the device registry's `device_id` when a device-registry
  entry is found, falling back to the previous slug-in-entity_id match otherwise.
- ESPHome dashboard tools (`esphome_compile_device`, `esphome_validate_config`, and others
  behind `_dash_ws_command`/`_dash_ws_spawn`) now attach a `diagnosis` block to a
  `"Cannot connect to ESPHome dashboard"` error, built from the Supervisor add-on's own
  `/addons/<slug>/info` (port-6052 mapping, ingress-only detection) with concrete advice
  instead of a bare connection error.

**Security**

- `GET /health` (see Changed above) no longer exposes `ha_url`, the tool count or the
  active tool-exposure policy to unauthenticated callers.
- Authenticating via `?token=<API_KEY>` in the query string now logs one deprecation
  warning per add-on start (never the key itself) and is documented as **removed in
  nexus 1.0.0** — prefer the `Authorization: Bearer` header.
- The Setup UI page and its README/Security docs now say explicitly that the Supervisor
  **Watchdog** toggle on the add-on's **Info** tab must be turned on separately —
  listing `watchdog:` in `config.yaml` does not enable it by itself, so an add-on that
  silently stopped restarting itself is now called out on the same protected page.

**Internal**

- New GitHub Actions CI (`.github/workflows/ci.yml`): `ruff check .` (required), `pytest`
  on Python 3.12 and 3.14, and a build-and-smoke-test job that builds the amd64 image
  from this repo's own `Dockerfile`/`build.yaml` and polls `/health` for HTTP 200.
- New E2E workflow (`.github/workflows/e2e.yml`, informational only): onboards a real,
  freshly started Home Assistant container and runs `tests_e2e` against it. Not required
  for merge yet — added as a required check only once observed green a few times in a row.
- `Dockerfile` now reads its base image from `build.yaml` via `ARG BUILD_FROM` for every
  architecture instead of hardcoding it (see Changed above); the runtime image itself
  (`python:3.12-alpine`) is unchanged.
- `ruff==0.16.1` pinned as a dev dependency; `ruff check .` is clean across the whole
  repo (tests/tests_e2e excluded from lint — see `pyproject.toml`'s `[tool.ruff]` comment).

## 0.21.0

**Added**

- MCP tool annotations on all 323 tools (`readOnlyHint`/`destructiveHint`/`idempotentHint`/
  `openWorldHint` + `title`) so clients can auto-approve reads and ask before destructive
  calls; every parameter now carries a schema description (`Field(description=...)`); tool
  descriptions rewritten to a single contract template (what it does, when to use / not
  for with the alternative tool, returns, errors, limits).
- `discover_get_tool_doc` also returns `input_schema` and `annotations` alongside the
  description, so a client can inspect a tool's full parameter schema and MCP hints
  without a separate `tools/list` round trip.
- Tool contract test suite (`tests/test_tool_contract.py`, `tests/test_discover_contract.py`,
  `tests/contract/`) — a golden API surface snapshot, tool/domain counts, and a per-tool
  lint guarding descriptions, annotations and overlap cross-references, so future changes
  to the tool surface fail loudly instead of drifting silently.

**Changed**

- Dependencies pinned to tested majors: `fastmcp>=3.2.4,<4`, `mcp>=1.27,<2`,
  `pydantic>=2,<3`, and upper bounds added for `fastapi`, `uvicorn`, `httpx`, `websockets`,
  `pyyaml` and `python-dotenv` — the add-on builds its image at install time, so an
  unpinned major meant every new install could silently run untested code.
- `helpers_reload_helpers` now returns `{"reloaded": [...], "failed": {domain: message}}`
  instead of a bare list, so a failed domain reload is visible instead of swallowed.
- Supervisor destructive tools (reboot/shutdown/restart-core and friends) return the
  common `{"error": "confirmation_required", "message": ..., "action": ...}` shape when
  called without `confirm=True`, instead of each tool inventing its own refusal format.

**Fixed**

- `automations_validate_automation_references` checked almost no services for classic
  automations — the legacy top-level `action:` list was skipped — and silently reported
  "nothing missing" when fetching live services/entities failed. It now reports
  `entities_check`/`services_check` (`"ok"`/`"unavailable"`) and `errors[]` naming which
  fetch failed.
- `automations_set_group` rejects `entities` combined with `add_entities`/
  `remove_entities` instead of calling `group.set` with an ambiguous mix.
- `entities_bulk_set_state` tags per-item failures with `error_type`
  (`validation`/`http`/`unexpected`) instead of a single undifferentiated error string.
- `themes_*` tools return `{"success": false, "error": "invalid_theme_name", ...}` for a
  bad theme name instead of raising.

**Removed**

- Dead `ha_client.read_config_file` (raised `NotImplementedError`, unused).

## 0.20.0

Cards could not be added to any modern (`type: sections`) dashboard view. A sections
view renders only `view.sections` — cards placed in `view.cards` appear exclusively in
edit mode, inside an "imported cards" block (verified in home-assistant/frontend
`src/panels/lovelace/views/hui-sections-view.ts`). `dashboards_add_card_to_view` writes
exactly there, and the only alternative, `dashboards_save_dashboard_config`, overwrites
the whole dashboard, so editing one section meant round-tripping a full config (140 kB /
16 views on a real instance) through the model.

- **New `dashboards_get_view_sections`**: lists a sections view's sections with their
  index, heading and card count — read it before addressing sections by index.
- **New `dashboards_add_card_to_section`**: inserts a card into one section (optional
  `position`), preserving every other view, section and view-level key.
- **New `dashboards_update_card_in_section`**: merges keys into a card (default) or
  replaces it (`merge=False`); returns the card before and after.
- **New `dashboards_remove_card_from_section`**: deletes a card and returns it, so the
  change can be undone with `add_card_to_section`.
- **New `dashboards_add_section_to_view`**: appends (or inserts) a section, defaulting to
  `{type: grid, cards: []}`.
- All five accept a **view path as `url_path`** (e.g. `'lukasz2'`) and then save the
  default dashboard — passing a view path to `lovelace/config/save` would otherwise create
  a stray dashboard. Views that are not `type: sections` are refused with a message
  pointing at `add_card_to_view`.
- **Fix documented tool count**: the manifest, README and `pyproject.toml` all claimed 325
  tools while the registry held 317 (the README's own per-namespace table summed to 317).
  The count is now measured from the FastMCP registry: **322**.
- **Tests**: `tests/test_dashboards_sections.py` — 12 tests covering section targeting,
  view-path resolution, non-sections rejection, index guards, position, merge/replace and
  removal.

A follow-up audit reviewed every registered tool against the live Home Assistant API and
fixed roughly 20 of them that called nonexistent endpoints, returned stale or wrong data,
or had gaps in path/input handling. **`blueprints_save_blueprint`** was added to close the
blueprint import → save gap, bringing the total to **323 tools across 29 domains**.

**Fixed**

- `ws_render_template` now waits for the follow-up WebSocket event and returns the
  rendered value instead of always `null`.
- `ws_listen_state_changes` counts only events of the target `entity_id`.
- `system_create_backup` picks the backup service that exists (`create` on
  Core/Container, `create_automatic` on Supervisor).
- `integrations_*` config/options flow tools and `remove_integration` use the REST
  config-entries API instead of non-existent WebSocket commands.
- `entities_get_entity_exposure` / `entities_list_exposed_entities` use
  `homeassistant/expose_entity/list`.
- `entities_turn_on` and `services_set_light_color` send `color_temp_kelvin` (`mireds`
  removed in HA 2026.3); deprecated `color_temp` is converted; `entities_turn_on` rejects
  light-only options for non-light domains.
- `zones_list_persons_in_zone` reads the zone's `persons` attribute (`zone.home` always
  returned empty).
- `zones_create/update/delete_zone` use `zone/create|update|delete`.
- `energy_save_energy_prefs` no longer sends `currency`/`energy_per_unit` (not accepted by
  `energy/save_prefs`); passing them now returns an error.
- `calendar_delete_event` uses `calendar/event/delete` (with optional
  `recurrence_id`/`recurrence_range`).
- `discover` namespaces now match the real mount prefixes (`card_builder` was indexed as
  `card`).
- **`esphome_*`**: the add-on slug is discovered dynamically (previously missed installs
  like `5c53de3b_esphome`); `compile`/`upload` use the Device Builder-compatible WebSocket
  spawn protocol; `validate_config` uses Device Builder's `/ws devices/validate`;
  `lvgl_add/delete_widget` write a `.bak` backup before rewriting YAML.
- `statistics_get_energy_statistics` no longer treats W (power) as an energy unit.
- **New `blueprints_save_blueprint`**: persists blueprint YAML fetched by
  `import_blueprint`, which until now only ever downloaded and validated;
  `import_blueprint`'s docstring no longer claims to save.
- `/health` and the Setup UI report the live tool count instead of a hard-coded 100.
- `dashboards_screenshot` no longer prepends `lovelace/` to custom dashboards' paths; it
  resolves the first path segment against registered dashboards and fails with
  `dashboard_list_unavailable` instead of guessing (#3).
- Add-on now declares a Supervisor `watchdog` on `/health`, so a crashed server is
  restarted automatically (mitigation for #4).

**Security**

- `files_*` path containment uses `Path.is_relative_to` (sibling directories like
  `config_old` could previously escape `/config`); `list_config_files` no longer leaks
  paths via an exception.
- `esphome` device-name parameters reject path traversal.
- `card_builder`: `upload_media_from_path` only reads media files under `<config>/www` or
  `/media`; `upload_image_from_url` accepts only `http(s)`, `image/*` and ≤15 MiB; SVG
  uploads (`upload_svg`/`upload_media_from_path`/`upload_image_from_url`/`upload_media`)
  are sanitized with an allowlist against stored XSS under the unauthenticated `/local/`
  path; `upload_media` restricts file types and size.
- `git_rollback_file` rejects paths outside `/config`.
- **Rotate your API key after upgrading.** On 0.19.x, the Setup UI (`GET /`) and
  `POST /regenerate` exposed the API key and accepted a key reset from any
  unauthenticated LAN caller — anyone on the local network could read the key at
  `http://<host>:7123/`, and it was also written to the add-on log at startup. Both
  are now restricted to HA ingress (`172.30.32.2` + `X-Ingress-Path`), a valid
  `Authorization: Bearer` header, or (standalone mode only) `localhost`.
- The access log redacts `?token=...` to `?token=***`; the API key is no longer
  printed at startup.
- `Authorization: Bearer` is now the documented, preferred auth for all clients that
  support headers; README examples fixed to Streamable HTTP (`--transport http`)
  instead of SSE.
- Added `SECURITY.md` (private vulnerability reporting).

**Docs**

- Tool descriptions rewritten for ~40 tools to match actual behaviour (e.g. automation
  config `id` vs `entity_id`, `set_group` being runtime-only, `git_diff`/`--stat`,
  backup/restore consequences, overlapping-tool boundaries); personal examples removed.

**Known issues**

- `esphome_clean_mqtt` has no confirmed equivalent in ESPHome Device Builder ≥2026.6.
- ESPHome dashboard tools need a reachable dashboard: Device Builder exposes only ingress
  by default (port 6052 disabled) — set `ESPHOME_DASHBOARD_URL` / enable the port.

## 0.19.1

Three diagnostic tools called Home Assistant endpoints that do not exist, so
every one of them failed on a live instance. Verified against `home-assistant/core`.

- **Fix `system_get_repairs`**: sent the WebSocket command `repairs/list`, which HA
  rejects with `unknown_command`. The registered command is **`repairs/list_issues`**
  (`components/repairs/websocket_api.py`).
- **Fix `system_get_system_health`**: called `GET /api/system_health`, which 404s —
  `system_health` registers no REST view, only the **`system_health/info`** WebSocket
  subscription. That command answers with an empty `result`, then streams an `initial`
  snapshot, one `update` per slow value and a final `finish`, so a plain request/response
  call could never read it. Added `ha_client._ws_collect_events` (generic subscription
  collector, returns partial data on timeout rather than failing) plus
  `merge_system_health_events` to fold the stream into one dict.
- **Fix `history_get_error_log`**: called `GET /api/error_log`, which HA registers
  **only when it logs to a file** (`if DATA_LOGGING in hass.data`). Supervisor installs
  default to `duplicate_log_file: false`, so the endpoint is absent and the tool 404'd.
  It now falls back to the `system_log/list` WebSocket command and renders those records
  as log-file-like text via `ha_client.format_system_log_entries`.
- **Tests**: first `pytest` suite in the add-on (`tests/`), covering all three fixes plus
  the Supervisor add-on options path. `pytest` added as an optional `dev` dependency.

## 0.19.0

- **LVGL display tools** (`esphome_*`): 7 new tools for AI-driven LVGL UI management on ESPHome devices — `lvgl_list_devices` (find LVGL-capable devices), `lvgl_get_pages` (list pages + widget counts), `lvgl_get_page_widgets` (inspect widgets with types/IDs/positions), `lvgl_get_styles` (theme + style definitions), `lvgl_validate` (client-side validation: unique IDs, page references — no Dashboard needed), `lvgl_add_widget` (add widget to page + save), `lvgl_delete_widget` (delete widget by id + save)
- `!lambda` / `!secret` / `!include` tags are preserved on YAML round-trip (NUL-encoded during parse, restored on dump)
- 325 tools across 29 domains

## 0.18.1

- **Fix `esphome_list_devices`**: `ha_devices` was always empty — detection now uses three strategies: config entry domain lookup, identifiers field, and manufacturer name (`Espressif` / `esphome`) as fallback. All AC units and Level sensor now appear correctly.

## 0.18.0

- **Scene CRUD** (`automations_*`): `get_scene_config`, `set_scene_config` (create/overwrite + auto-reload), `delete_scene` (confirm gate)
- **`esphome_write_config`**: write ESPHome YAML to `/config/esphome/` with `!secret`-aware validation
- **New `statistics_*` namespace** (4 tools): `list_statistic_ids`, `get_statistics` (sum/mean/min/max by hour/day/week/month), `get_energy_statistics` (auto-discovers kWh/m³ sensors), `get_statistics_metadata`
- 318 tools across 29 domains

## 0.17.0

- **New `esphome_*` namespace** (10 tools): `list_devices` (configs + HA registry + online status), `get_config`, `get_device_entities`, `compile_device`, `validate_config`, `upload_device` (OTA), `clean_mqtt`, `get_addon_info`, `get_addon_logs`, `ping_dashboard`
- Dashboard URL configurable via `ESPHOME_DASHBOARD_URL` env var
- 302 tools across 28 domains

## 0.16.0

- **`system_get_updates`**: list pending updates for core, add-ons, HACS, custom components
- **`system_get_system_health`**: health check of all HA subsystems
- **`system_get_repairs`**: active repair issues from HA repair centre
- **`automations_validate_automation_references`**: live cross-check of every entity_id and service in automation YAML against the running HA instance
- **`automations_list/set/remove_group`**: group entity CRUD
- **`dashboards_add/remove/update_dashboard_resource`**: Lovelace JS/CSS resource management
- 292 tools across 27 domains

## 0.15.0

- Pagination and field projection on list tools (`page`, `page_size`, `fields`)
- Confirmation gates on all destructive operations (`confirm=True`)
- **`automations_validate_best_practices`**: static linter (7 rules: missing modes, empty conditions, deprecated keys, etc.)
- **`dashboards_screenshot`**: render any Lovelace view to PNG via Puppet engine
- 285 tools across 27 domains

## 0.14.0

- Card Builder UX layer: `design_principles`, `list_design_patterns`, `get_design_pattern`, `design_for_intent`
- MCP prompts for guided card creation workflows

## 0.13.0

- Card Builder schema sync against upstream Mushroom/custom-cards 2.3.0
- `check_schema_sync` tool to detect drift

## 0.12.0

- Card Builder: compact marketplace-style recipes (grid + absolute layouts)
- `build_from_recipe` high-level builder

## 0.11.0

- Card Builder canvas root + in-session media generation (SVG, PNG upload)
- 276 tools

## 0.10.0

- Card Builder: 10 turnkey card templates (`make_template_card`)
- 274 tools

## 0.9.0

- Card Builder: full styles knowledge embedded (`list_style_categories`, `list_style_targets`, `list_style_snippets`, `build_styles`)
- 270 tools

## 0.8.0

- Self-documenting Card Builder: `list_block_types`, `get_block_schema`, `list_button_toggle_features`
- 264 tools

## 0.7.0

- BM25 full-text tool search (`discover_tool_search`)
- 259 tools across 27 namespaces

## 0.6.0

- Snapshot tools (`snapshot_get_snapshot`, `snapshot_get_area_snapshot`)
- Last-trace helpers (`get_last_automation_trace`, `get_last_script_trace`)
- HA custom YAML tag support in `files_validate_yaml_content` (`!include`, `!secret`, `!env_var`)
- Bulk voice exposure (`entities_bulk_set_entity_exposure`)
- 248 tools

## 0.5.0

- Card Builder integration (38 tools): CRUD, style presets, CSS custom properties, media upload, renderer config
- 244 tools across 25 namespaces

## 0.4.0

- Config flows (install integrations like in the UI)
- Voice pipelines CRUD
- Themes management
- 227 tools

## 0.3.0

- Initial public release: 202 tools across 21 namespaces
