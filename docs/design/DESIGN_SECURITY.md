# Security

The threat model: what Proccoli protects, from whom, where the trust
boundaries are, and which test checks each mitigation.

> This is also described in [SECURITY.md](../../SECURITY.md) (what's most
> sensitive, how to report), [files-and-privacy.md](../user-guide/files-and-privacy.md)
> (the user's view of the files) and [§11.1](11-cross-cutting-concerns.md)
> (what runs as administrator, the helper's earlier review). A change to
> one updates the others with it.

Two reviews found and fixed the issues below:
[Spike 1](spikes/spike-01-security-root-sudo-and-privilege-escalation.md)
(root, sudo and privilege escalation: S1–S8) and
[Spike 2](spikes/spike-02-security-a-second-review-beyond-root.md)
(what other people, devices and programs feed Proccoli: N1–N6).

## Assets

| Asset | Where | Who may read it |
|---|---|---|
| Root | `proccoli-helper` through `pkexec` | Nobody without an administrator's password, each time for actions on processes |
| Other users' processes | signals, priority, affinity via the helper | Only after `auth_admin` |
| A person's history and log | `~/.local/state/proccoli/` (`history.sqlite3`, the log, the lock) | That person: files `0600`, folder `0700` |
| The machine's history | `/var/lib/proccoli/` (Feature [25](features/feature-25-a-recorder-for-the-whole-machine.md)) | root and the `proccoli` group: files `0640`, folder `0750`, `UMask=0027` |
| Live readings | the `io.github.mamadingleberry.Proccoli.Metrics` D-Bus interface | the person (session bus); the `proccoli` group and root (system bus) |
| Every process's I/O counters, memory module details | helper `processes`, `dmidecode` | the person, after a password |
| Exported statistics | a folder the person picks (*Export Statistics*) | That person: files `0600`, folder `0700` ([Bug 37](bugs/bug-37-exports-are-readable-by-other-users.md)) |
| The browser view | `proccoli --web` on `127.0.0.1:8737`; its sign-in code `~/.local/state/proccoli/web-token` (`0600`) | That person, through a browser holding the cookie the code buys ([Feature 16](features/feature-16-a-web-gui-hosted-locally.md)) |
| The person's screen | markup in labels and dialogs | not something other users should control |

## Attackers and what they could try

| Attacker | Needs | Could try |
|---|---|---|
| A program the person runs | Code as the person | Reuse a password prompt or a kept authorisation; replace the helper; plant code next to it |
| Another local user | An account | Name a process to inject markup; read the machine's history or readings |
| A member of the `proccoli` group | Group membership | Feed the machine recorder a forged or endless stream; flood `Retry` / `Subscribe` |
| The `proccoli` user, compromised | A bug in the machine recorder first | Plant a view or trigger in the shared history that the window runs |
| A USB device or a failing tool | Plugging it in | Text with markup or control characters in a model name or error |
| A web page the person visits | Their browser | Read `127.0.0.1:8737` from its script (CSRF, DNS rebinding); frame the page |
| Another local user, at the port | An account | Connect to `127.0.0.1:8737` and guess the code |
| Whoever can write the build folder | Code as the person, before `sudo install.sh` | Change what root installs |

## What runs with which rights

| Program | Runs as | Started by | Rights |
|---|---|---|---|
| `proccoli-gui` | the person | the desktop | the person's; never `sudo`, setuid or capabilities |
| `proccoli` (per-user recorder) | the person | `proccoli.service` (user unit) or D-Bus activation | the person's; never elevates (`gpu_elevate=False`) |
| `proccoli --web` | the person | `proccoli-web.socket` (user unit, `127.0.0.1:8737`) on the first request, or by hand | the person's; reads only, never elevates; leaves after 5 min idle |
| `proccoli --system` | the `proccoli` system user (`adduser --system`, no login) | `proccoli-system.service`, off until an administrator enables it | none: empty `CapabilityBoundingSet=`, `NoNewPrivileges`, `ProtectSystem=strict`, `ProtectHome`, `SystemCallFilter=@system-service`, `AF_UNIX AF_NETLINK` only, `MemoryMax=512M` |
| [`proccoli-helper`](../../src/proccoli/helper/proccoli_helper.py) | root | `pkexec`, per the [polkit policy](../../data/io.github.mamadingleberry.Proccoli.policy) | `signal`, `renice`, `affinity`, `processes`: `auth_admin` every time; `dmidecode`, `gpu-top`: `auth_admin_keep` |
| `intel_gpu_top` | root | only the helper's `gpu-top`, fixed arguments (no `-o`) | stopped when Proccoli stops reading |

## Trust boundaries

```mermaid
flowchart LR
    subgraph Session["The user session (the person's uid)"]
        GUI["proccoli-gui"]
        REC["proccoli (per-user recorder)"]
        OTHER["any other program they run"]
        STATE[("~/.local/state/proccoli<br/>0700 / 0600")]
        WEB["proccoli --web<br/>127.0.0.1:8737"]
    end
    subgraph Browser["A browser on this computer"]
        PAGE["Proccoli's page<br/>(cookie)"]
        SITE["any other site's script"]
    end
    PAGE -- "GET, Host/Origin checked, cookie" --> WEB
    SITE -. "refused: Origin, Host, no cookie" .-> WEB
    WEB --> STATE
    subgraph SessionBus["Session D-Bus"]
        SM["…Proccoli.Metrics<br/>(the person's recorder)"]
    end
    subgraph Root["Root via pkexec"]
        PK["pkexec + polkitd<br/>auth_admin / auth_admin_keep"]
        H["proccoli-helper<br/>python3 -I, args validated"]
        IGT["intel_gpu_top<br/>fixed arguments"]
    end
    subgraph SystemBus["System D-Bus"]
        SYM["…Proccoli.Metrics<br/>own: proccoli user; send: group proccoli;<br/>AttachDetail: root only"]
    end
    subgraph Machine["The system recorder's user (proccoli)"]
        MR["proccoli --system<br/>no capabilities, sandboxed"]
        MDB[("/var/lib/proccoli<br/>0750 / 0640")]
    end
    GUI -- "pkexec /usr/libexec/…/proccoli-helper (root-owned path)" --> PK --> H --> IGT
    OTHER -. "pkexec helper … (asks again)" .-> PK
    REC --> STATE
    GUI --> STATE
    REC --- SM
    GUI -- "Subscribe, AttachDetail(fd)" --> SM
    GUI -- "group proccoli: Subscribe" --> SYM
    MR --- SYM
    MR --> MDB
    GUI -- "read-only, trusted_schema=OFF" --> MDB
```

The person's own programs share one trust domain: any of them can
already read their history and talk to their recorder, so the session
bus has no caller checks. A local TCP port is not inside that domain:
other users and any web page's script can reach it, so the browser view
checks every request (code, cookie, `Host`, `Origin`). The boundaries that matter are **the person
→ root** (pkexec), **another user → the person's window** (process
names, the machine's history) and **a group member → the machine
recorder** (the system bus).

## Threats and mitigations

STRIDE: **S**poofing, **T**ampering, **R**epudiation, **I**nformation
disclosure, **D**enial of service, **E**levation of privilege. Tests are
under `tests/`.

| # | STRIDE | Threat | Mitigation | Test |
|---|---|---|---|---|
| T1 | E | A program edits a source checkout's helper (or plants `json.py` beside it); the next prompt runs it as root | Only an installed helper that root alone can change is run (`core/trust.py`: file and every folder above root-owned, not group/world-writable, symlinks resolved); a checkout's only with `PROCCOLI_DEV_HELPER=1` | `test_trust.py` `TrustTest` (all); `test_privileged.py` `test_untrusted_installed_helper_is_refused`, `test_source_checkout_needs_an_explicit_opt_in`, `test_opt_in_still_needs_a_trusted_python` |
| T2 | E | The helper's interpreter loads code from its folder or `PYTHON*` variables | Shebang `#!/usr/bin/python3 -I`; no Proccoli imports | `test_helper.py` `test_runs_isolated`, `test_no_proccoli_imports`, `test_script_runs_standalone` |
| T3 | E | A Proccoli-branded prompt runs `intel_gpu_top -o /etc/…` as root (S1) | No polkit action for any program but the helper; `gpu-top` has fixed arguments ([Bug 30](bugs/bug-30-a-proccoli-prompt-can-run-intel-gpu-top-as-root.md)) | `test_packaging.py` `test_only_the_helper_runs_as_root`, `test_policy_points_at_the_installed_helper`; `test_helper.py` `test_fixed_arguments`; `test_gpu.py` `test_an_older_helper_never_runs_it_as_root`, `test_no_helper_never_runs_it_as_root` |
| T4 | E, T | A kept authorisation lets another program kill or renice any process (S2) | `auth_admin` every time for `signal`, `renice`, `affinity`, `processes` ([Bug 31](bugs/bug-31-one-password-acts-on-any-process-for-minutes.md)) | `test_packaging.py` `test_every_helper_subcommand_has_an_action` |
| T5 | T, S | Bad arguments, PID 1, the helper itself, non-ASCII digits | Every argument validated (`_digits`, ranges, `cardN`); exit 2 without acting | `test_helper.py` `test_bad_arguments_exit_2_without_acting`, `test_refuses_its_own_pid` |
| T6 | S, T | A PID reused during the prompt is killed instead (S3) | `PID@STARTTIME` only (protocol 4); signals through a pidfd after the check | `test_helper.py` `test_reused_pid_is_left_alone`, `test_matching_start_time_is_signalled`, `test_without_pidfds_it_still_checks`, `test_renice_and_affinity_check_identity`; `test_privileged.py` `test_identities_reach_the_command_line` |
| T7 | D | A root `intel_gpu_top` or `dmidecode` outlives Proccoli or hangs | The helper stops (then kills) its child when a write fails; `dmidecode` has a timeout | `test_helper.py` `test_child_is_stopped_when_the_app_stops_reading`, `test_a_child_ignoring_sigterm_is_killed`, `test_slow_dmidecode_is_an_error_not_a_crash` |
| T8 | I | Another user reads a person's history or log | Files `0600` in a `0700` folder, set with `fchmod` even on an older file | `test_applog.py` `test_files_are_private`; `test_history_store.py` `test_private_file_and_folder`, `test_a_persons_history_is_private` |
| T9 | I | Someone outside the group reads the machine's history | `0640` in `0750`, `UMask=0027`, `StateDirectoryMode=0750` | `test_history_store.py` `test_the_machines_history_is_group_readable`; `test_packaging.py` `test_the_machine_recorder_and_its_unit` |
| T10 | S, I | Another program owns the system bus name, or a non-member listens | Only the `proccoli` user may own it; only the group and root may send; readings unicast to subscribers | `test_packaging.py` `test_the_machine_bus_policy`, `test_dbus_daemon_reads_the_policy`; `test_metrics_service.py` `test_on_the_system_bus_readings_go_to_subscribers_only` |
| T11 | T, D | A group member forges GPU details or sends an endless object (S4) | `AttachDetail` root-only in the bus policy and in the recorder (`caller_uid`); 1 MiB cap per stream object ([Bug 32](bugs/bug-32-a-group-member-can-exhaust-or-forge-gpu-details.md)) | `test_metrics_service.py` `test_on_the_system_bus_only_root_attaches_a_stream`; the library's `tests/test_jsonstream.py` (`mamadingleberry-app`, from [Feature 82](features/feature-82-the-basic-modules-and-logging-from-the-shared.md)) `test_an_object_that_never_ends_is_dropped`, `test_the_cap_leaves_real_objects_alone` |
| T12 | D | A group member floods `Retry` or `Subscribe` (S7) | One `Retry` per caller per interval; capped subscribers | `test_hardening.py` `test_retry_once_per_interval_per_caller`, `test_subscribers_are_capped`; `test_metrics_service.py` `test_on_the_system_bus_readers_and_retries_are_limited` |
| T13 | E | A bug in the machine recorder reaches more than it needs (S5) | The unit's sandbox (table above), exposure score under 4 | `test_packaging.py` `test_the_machine_recorder_and_its_unit`, `test_the_machine_unit_verifies`, `test_the_machine_unit_scores_well` |
| T14 | E | A recorder asks for a password, or root, on its own | Recorder profiles never elevate | `test_metrics.py` `test_gpu_details_never_elevate`; `test_machine_config.py` `test_a_recorder_profile` |
| T15 | T | A compromised `proccoli` user plants a view or trigger in the shared history (N4) | Read-only opens and `PRAGMA trusted_schema = OFF` on every connection | `test_hardening.py` `test_every_connection_distrusts_the_schema` |
| T16 | S, T | Process names or device text read as markup: hidden text, clickable links (N2, N3) | Dynamic text to markup widgets is escaped ([Bug 34](bugs/bug-34-process-names-and-device-text-read-as-markup.md)) | `test_static.py` `test_dynamic_text_is_plain`; `test_ui_widgets.py` `test_info_row_escapes_markup` |
| T17 | T, R | Control characters in `--plain` or a log line move the cursor or fake a log line (N6) | `core/textsafe.py`: `printable`, `single_line` | `test_hardening.py` `test_control_characters_become_visible`, `test_the_log_never_writes_control_characters`, `test_plain_lines_are_single_and_printable` |
| T18 | I | The *Switch To* extension gave every program the window titles (N1) | Removed; a left-over copy is uninstalled ([Bug 33](bugs/bug-33-the-switch-to-extension-shares-window-titles.md)) | `test_system.py` `test_the_window_removes_a_left_over_copy` |
| T19 | T | Malware changes a `.deb` or script before root installs it (S6) | `SHA256SUMS` with every release; signed tags when a key is set ([Feature 58](features/feature-58-hardening-and-verifiable-releases.md)) | `test_packaging.py` `test_checksums_for_every_package` |
| T20 | R | Who did what as root | polkit and pkexec log each authorisation to the journal; Proccoli adds nothing | none (outside Proccoli) |
| T21 | I | Exported statistics readable by everyone on the machine | Files `0600`, the new folder `0700` whatever the umask ([Bug 37](bugs/bug-37-exports-are-readable-by-other-users.md)) | `test_history_store.py` `test_an_export_is_readable_only_by_you`, `test_history_export_range.py` `test_the_database_copy_is_readable_only_by_you` ([Bug 43](bugs/bug-43-an-exports-database-copy-is-readable-by-other.md)) |
| T22 | I, S | Another user, or a web page's script, reads the browser view's readings and processes | `127.0.0.1` only; a random code (`0600`) in the URL's `#fragment` (never sent to a server or in a `Referer`), good for one sign-in (a code caught from a browser's command line or history lets nobody in), traded for an `HttpOnly`, `SameSite=Strict` cookie that is random, kept only in the server's memory and good for 12 hours: browsers send a `127.0.0.1` cookie to every port there, so one caught by another user's listener tells nothing of the code and dies with the server ([Bug 48](bugs/bug-48-another-user-can-reuse-the-browser-views-sign.md)); both compared in constant time | `test_web.py` `test_the_page_is_open_and_the_readings_need_the_cookie`, `test_the_session_needs_the_token_not_the_cookie`, `test_the_cookie_is_not_the_token_and_stays_on_this_site`, `test_a_token_lets_a_page_in_once`, `test_each_sign_in_gets_a_random_cookie_of_its_own`, `test_a_cookie_stops_working_when_its_time_is_up`, `test_a_cookie_from_an_earlier_run_is_refused`, `test_the_socket_listens_on_this_computer_only` |
| T23 | S, T | DNS rebinding or cross-site requests reach the port; something writes through it | `Host` and `Origin` must name `127.0.0.1` or `localhost` at this port; `GET` and `HEAD` only; static files by name, no paths; a refused request doesn't count as use, so another user can't keep the view from stopping ([Bug 49](bugs/bug-49-refused-requests-keep-the-browser-view-from-going.md)) | `test_web.py` `test_only_this_computers_names`, `test_no_other_site_may_ask`, `test_only_reads`, `test_refusals`, `test_refused_requests_dont_keep_it_running` |
| T24 | T, I | A device or process name runs script in the page, or the page is framed | Text set with `textContent`, never HTML; `Content-Security-Policy: default-src 'none'`, `frame-ancestors 'none'`, `X-Frame-Options: DENY`, `no-referrer` | `test_web.py` `test_the_page_with_its_protections`, `test_text_only_never_html` |
| T25 | I | The sign-in code ends up in a log | Refusals give a reason without the code, a guess or the cookie | `test_web.py` `test_a_refusal_never_names_a_token_or_cookie` |
| T26 | T, I | The user guide's pages (Markdown made into HTML) run script, link to `javascript:`, or reach files outside the guide | Every piece of text escaped; links kept only as `http(s)`, `mailto`, `#anchor` or the guide's own addresses; no script in the template, and the same Content-Security-Policy; pages and pictures served by name from a list made at start, so no path leaves the guide; the help address carries no sign-in code ([Feature 75](features/feature-75-the-user-guide-from-the-app.md)) | `test_guide.py` `test_every_piece_of_text_is_escaped`, `test_links_are_kept_only_where_safe`, `test_nothing_outside_the_guide_is_answered`; `test_web.py` `test_the_guide_serves_only_its_own_files`, `test_help_opens_the_guide_without_the_token` |
| T27 | I | Bluetooth addresses, which identify a person's devices, reach the window, the browser view, the history or an export | The recorder uses an address only to find a device's battery; readings carry each device's name, kind, battery, sound format and key, never its address ([Feature 76](features/feature-76-a-bluetooth-page-with-its-devices-and-batteries.md)). The history keeps a device's battery under its key, a keyed hash of the address whose secret is in the same file's `meta` table ([Feature 77](features/feature-77-bluetooth-traffic-graph-and-history.md)): exports and the browser view never carry the secret, but someone holding the file itself (or an export with *Include the database*) could test a known address against it | `test_bluetooth.py` `test_no_address_crosses`, `test_addresses_stay_out_of_the_description`, `test_the_same_key_run_after_run_and_no_address`, `test_an_export_names_the_battery_by_its_device` |

## Accepted risks

| Risk | Why accepted |
|---|---|
| `dmidecode` and `gpu-top` keep the password for a few minutes (N5) | Read-only, fixed arguments; if polkit keys it by session, other programs could read memory module details or Intel GPU counters meanwhile |
| `renice` and `affinity` check identity, then act (sub-millisecond race) | The syscalls have no pidfd form |
| The session bus has no caller checks | Every caller is the person, who can read the same files |
| Other users' command lines aren't recorded | By design: the machine recorder has no `CAP_SYS_PTRACE` |
