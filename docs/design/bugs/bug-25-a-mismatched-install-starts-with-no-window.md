# Bug 25: A mismatched install starts with no window

Plan: [plan/bugs/bug-25-a-mismatched-install-starts-with-no-window.md](../../plan/bugs/bug-25-a-mismatched-install-starts-with-no-window.md)

*Fixed.*

```mermaid
flowchart LR
    B["build of work in progress<br/>version 0.6.0"] --> I["apt: proccoli 0.6.0 'already installed'<br/>only proccoli-gui replaced"]
    I --> K["new window, old schema:<br/>KeyError building the sidebar"]
    K --> H["half-built window stays registered:<br/>process runs, nothing on screen"]
```

Fixed: dev builds versioned `X.Y.Z+dev.<time>.<commit>` (apt replaces
both); a failed window replaced by a start-up error window; a schema check
that names the package to reinstall.
