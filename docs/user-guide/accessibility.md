# Accessibility and keyboard shortcuts

[User guide](../USER-GUIDE.md) › Accessibility

## Color blindness

Five chart palettes stay distinguishable with each kind of color
blindness: *Okabe–Ito*, *Tol Bright*, *Tol Vibrant*, *Tol Muted* and
*Viridis* (Preferences → *Appearance*). Every picture in this guide uses
one of them. Color is never the only sign: every line has its name in
the legend and the hover box, every bar its percentage, and times with no
data are shaded with stripes.

*Tol Vibrant* on a GPU's *Details* tab, and *Viridis* (light to dark as
well as by hue) on each core's usage:

| Light | Dark |
|---|---|
| ![Tol Vibrant (light)](../screenshots/palette-tol-vibrant-light.png) | ![Tol Vibrant (dark)](../screenshots/palette-tol-vibrant-dark.png) |
| ![Viridis (light)](../screenshots/palette-viridis-light.png) | ![Viridis (dark)](../screenshots/palette-viridis-dark.png) |

## Contrast

The *High Contrast Light* and *High Contrast Dark* styles (Preferences →
*Appearance*), here with *Tol Bright*:

| High Contrast Light | High Contrast Dark |
|---|---|
| ![High Contrast Light](../screenshots/style-high-contrast-light.png) | ![High Contrast Dark](../screenshots/style-high-contrast-dark.png) |

## Keyboard

Every page, menu and dialog works from the keyboard. F1 (or Ctrl+?) shows
the shortcuts:

| Light | Dark |
|---|---|
| ![Keyboard Shortcuts (light)](../screenshots/shortcuts-light.png) | ![Keyboard Shortcuts (dark)](../screenshots/shortcuts-dark.png) |

| Keys | Action |
|---|---|
| F9 | Show or hide the sidebar |
| F10 | Open the main menu |
| Alt+Left / Alt+Right | Back / forward to the pages you visited |
| Alt+Up / Alt+Down | Move the selected sidebar entry |
| Ctrl+Shift+Left / Right | Move the focused toolbar button |
| F2 (or Ctrl+,) | Preferences |
| F1 (or Ctrl+?) | Keyboard shortcuts |
| Ctrl+Q | Quit |
| Ctrl+F | Search Apps or Processes |
| Ctrl+I | Information about the selected app or process |
| Delete | End the selected app or process |
| Ctrl+Delete | Kill the selected app or process |

`proccoli --watch` has its own keys ([In a terminal](terminal.md)).

## Screen readers, text and the pointer

- **Screen readers:** charts, bars and buttons have names a screen
  reader reads, and each sidebar entry says its current reading.
- **Text size:** Proccoli's text, the charts' labels included, follows
  GNOME's *Large Text* setting.
- **The pointer** turns into a hand over everything that opens something
  when clicked.
