# Apps and processes

[User guide](../USER-GUIDE.md) › Apps and processes

## Apps

The apps you're running, each with the processor, memory, drive and
graphics use of all its processes combined. Processes that aren't part of
an app (the desktop's own, services) are under *System*.

| Light | Dark |
|---|---|
| ![The Apps page (light)](../screenshots/apps-light.png) | ![The Apps page (dark)](../screenshots/apps-dark.png) |

## Processes

Every process on the system, with columns you choose (Preferences →
*Tables*): name, ID, user, memory, processor, graphics, drive reads and
writes, priority and more.

| Light | Dark |
|---|---|
| ![The Processes page (light)](../screenshots/processes-light.png) | ![The Processes page (dark)](../screenshots/processes-dark.png) |

## What you can do

- **Sort:** click a column header; click it again to reverse.
- **Search:** Ctrl+F, then type part of a name.
- **Right-click a row** (or use the buttons at the bottom) for
  *Information*, *End*, *Kill*, *Halt* and *Continue*. Processes also has
  *Options*. Select several rows to act on them all.
- **Information** (Ctrl+I): what the app or process is using now, and
  since when it's been running.

  | Light | Dark |
  |---|---|
  | ![An app's Information (light)](../screenshots/app-information-light.png) | ![An app's Information (dark)](../screenshots/app-information-dark.png) |
  | ![A process's Information (light)](../screenshots/process-information-light.png) | ![A process's Information (dark)](../screenshots/process-information-dark.png) |

- **Options** (Processes): the process's priority, and which processor
  cores it may run on (*Processor Affinity*).

  | Light | Dark |
  |---|---|
  | ![A process's Options (light)](../screenshots/process-options-light.png) | ![A process's Options (dark)](../screenshots/process-options-dark.png) |

- **End** (Delete) asks the app or process to quit; **Kill**
  (Ctrl+Delete) stops it at once; **Halt** pauses it and **Continue**
  resumes it.

Acting on another user's processes, and seeing their drive activity,
needs [administrator rights](devices.md#administrator-rights).

**Processor use:** with Preferences → *Tables* → *Normalize Processor
Usage* on (the default), each app's or process's processor use is its
share of the whole processor, so the column adds up to the total. Off,
one fully busy core is 100 %, as in `top`.
