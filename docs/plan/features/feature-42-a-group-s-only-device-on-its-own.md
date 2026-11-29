# Feature 42: A group's only device shown on its own

Design note: [design/features/feature-42-a-group-s-only-device-on-its-own.md](../../design/features/feature-42-a-group-s-only-device-on-its-own.md)

*✅ Built; in v0.9.0.*

**Asked for (2026-11-29):** "where's the feature for only showing single
sidebar entries whenever the group only has 1?", then "Let's log and
then implement the new feature".

**Goal:** a kind with only one device (one GPU, one drive) shows that
device as a sidebar entry of its own, not under a group of one; the group
forms when a second device of that kind turns up.

This reverses [Feature 18](feature-18-overview-pages-for-groups-of-devices.md)'s
"always group" by default, and keeps it as a choice: Feature 18 grouped
always so that nothing moves when a second drive is plugged in, and
*Group a Single Device* keeps that for whoever prefers it.

**Decisions (made while building; the user can change the default):**

- A new setting, `sidebar-group-single-devices`, **off by default**, so
  a single device stands on its own, as asked.
- The switch sits in Preferences → Sidebar → *Groups*, below the kinds'
  switches ([Feature 35](feature-35-optional-sidebar-groups.md)).
- A kind turned off there stays ungrouped whatever its count.

## Steps

| Step | Create / change | Test |
|---|---|---|
| F42.1 | `ui/sidebar_groups.py`: `forms_group(members, single)` and `SINGLE_SETTING`; the schema key | `SingleDeviceTest` in `tests/test_sidebar_groups.py` |
| F42.2 | `MainWindow._sync_groups` counts each kind's devices and asks `forms_group`; it follows the new setting | `test_ui_groups`: `test_a_single_device_stands_on_its_own`, `test_two_devices_group_whatever_the_setting`; `test_the_group_goes_with_its_last_device` sets the switch |
| F42.3 | Preferences: *Group a Single Device* | `test_single_devices_switch` in `tests/test_ui_dialogs.py` |
| F42.4 | User guide, [§9.2](../../design/09.2-window-behaviour.md), [§11](../../design/11-cross-cutting-concerns.md) | `make check`; `make screenshots` (the demo's two GPUs still group, so its scenes are unchanged) |

## Found while doing it

- The icon test in `tests/test_ui_shell.py` uses a fixture machine with
  one GPU; it turns *Group a Single Device* on, since it checks the
  groups' icons.
- `tests/test_static.py` lists settings keys that are used through a
  constant; `SINGLE_SETTING` joins `GROUPED_SETTING` there.

**Cost:** 18.8 min; 31 model calls; 17,324 output tokens, 31,162 new input tokens, 6,031,623 cached input tokens re-read; ~$1.80 at API prices.
