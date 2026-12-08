# 12. Open decisions

Questions about the whole design that aren't settled. A settled one keeps
its row with the answer; questions about one feature live in that
feature's file (and in DESIGN.md's *Requires Human Input* lists until
asked).

| # | Question | Now |
|---|---|---|
| 1 | Licence | **Decided:** 0BSD ([§11](11-cross-cutting-concerns.md)) |
| 2 | Final app name and ID | **Decided:** Proccoli, `io.github.mamadingleberry.Proccoli` (renamed in v0.1.0) |
| 3 | Should intel_gpu_top_gui stay its own app, or wrap Proccoli's `gpu.intel_gpu_top`? | **Decided for Proccoli:** its modules were copied in, then moved onto Proccoli's shared charts (v0.3.0); intel_gpu_top_gui itself is left as it is |
| 4 | A battery page? | **Decided:** built (v0.1.0); desktops without a battery don't show one |
| 5 | Periodic rescans or GUdev for hotplug? | Open: rescans every few seconds in the recorder; revisit if their cost shows in profiling |
| 6 | How do several machines' recorders reach one window or Web UI (discovery, authentication, encryption)? | **Decided** (2026-11-28): over SSH with the user's keys (`proccoli --watch --json` on each machine, only while shown), so the machines listen on nothing; only the hub's web page listens on the home network, with TLS and a token, for phones ([Feature 17](features/feature-17-the-web-gui-for-machines-on.md)) |
| 7 | A recorder per user, or one for the whole machine? | **Decided:** both. Per user by default; an administrator can turn on the machine's ([Feature 25](features/feature-25-a-recorder-for-the-whole-machine.md): settings from `/etc`, the `proccoli` group reads it, members' own recorders stand down while it runs, and everyone else keeps theirs: Bug 51) |
| 8 | In what order to make the refactors proposed on 2026-11-29 (Features 43–53)? | Open. Suggested: [47](features/feature-47-history-reading-and-writing-apart.md) and [53](features/feature-53-a-history-per-machine-with-schema-migrations.md) (small, unblock the rest), then [43](features/feature-43-a-versioned-readings-protocol.md) and [44](features/feature-44-one-recorder-client-for-every-reader.md) before Feature 16's server, [45](features/feature-45-a-package-per-program.md) and [46](features/feature-46-display-free-views-shared-by-every-front-end.md) alongside it; [49](features/feature-49-stable-device-identity.md) before [50](features/feature-50-arm-and-other-non-pci-hardware.md); [48](features/feature-48-the-window-reads-only-from-a-recorder.md), [51](features/feature-51-layered-settings-for-every-program.md) and [52](features/feature-52-one-process-sampler-for-every-front-end.md) when their features need them |
| 9 | Should people choose a page's sections (rename them, move a device to another, or turn sections off)? | Open. Sections are fixed per kind today ([Feature 56](features/feature-56-graphs-in-sections-on-every-page.md)); on short windows their headers cost height, which a *Compact* choice could give back |
| 10 | How does Proccoli get the shared library, under what name and license, and where do its standards live? | **Decided** (2026-11-30): a synced copy in Proccoli's tree (`src/mamadingleberry_app/`, with `core` and `ui` halves), 0BSD, the rules in the skills repository and their code in the library (planned in `mamadingleberry-app`, its Feature 1; [Feature 69](features/feature-69-a-shared-app-library.md) moved there) |
