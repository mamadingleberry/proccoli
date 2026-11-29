# Feature 23: Icons Only on narrow windows

Plan: [plan/features/feature-23-icons-only-on-narrow-windows.md](../../plan/features/feature-23-icons-only-on-narrow-windows.md)


*[PLAN.md, Feature 23](../../plan/features/feature-23-icons-only-on-narrow-windows.md).* *Built* (B with C): the window's width picks how the
sidebar shows; the user's choice is never overwritten. Details in
[§9.2](../09.2-window-behaviour.md).

```mermaid
flowchart TB
    W["window width"] --> F{"≥ 780 sp?"}
    F -- yes --> U["the user's mode:<br/>Full · Icons Only · Hidden"]
    F -- no --> N{"≥ 400 sp?"}
    N -- yes --> I["Full → icons only, beside the content<br/>Icons Only → as chosen<br/>Hidden → hidden"]
    N -- no --> O["overlay, closed until asked<br/>(today's behaviour, below 780 sp)"]
    U & I & O --> M["menu marks the user's mode<br/>(+ Show the Sidebar when folded away)"]
```

- `sidebar_style.shown_style(style, width)` is pure; the window only
  applies it, and `SidebarVisibility` never saves a style the width chose.
- The note under the menu's modes is an item, *Show the Sidebar*, there
  only while the sidebar is folded away (its action exists only then).
