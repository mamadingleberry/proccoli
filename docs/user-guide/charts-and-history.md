# Charts, history and exporting

[User guide](../USER-GUIDE.md) › Charts, history and exporting

## Reading a chart

Hover over a chart on a page or the Overview to see each line's value at
that moment, and how long ago it was. With *Graph Axes* on, every chart
has a value scale on its left: percentages, and speeds, clocks, power and
temperatures in your *Data Unit Prefix*, network bits and *Temperature
Unit* (Preferences → *Appearance*).

Charts start full: when Proccoli starts, or you change the *Graph Time
Range* or *Update Interval*, they show the readings it kept before,
redrawn for the new range, and so do the GPU *Details* charts.

## Time range

The toolbar's *Time Range* sets how much time every chart shows: 30
seconds to a day, or *Custom…*, any number of seconds, minutes, hours or
days from 10 seconds to 30 days. The time axis follows: seconds, minutes,
hours or days.

| Light | Dark |
|---|---|
| ![A custom range of 3 days (light)](../screenshots/custom-range-light.png) | ![A custom range of 3 days (dark)](../screenshots/custom-range-dark.png) |

Ranges of 30 minutes or more show each point as the average of several
readings, so a day takes no more memory than ten minutes, and 30 days no
more than a day; a short spike looks smaller there than at a shorter
range. Beyond a day, charts are drawn from each minute's average in the
history, so 30 days is the longest range. Without *Keep History*, a chart
only shows this run, and at a long range each point appears once its
readings are in (at 30 days, every 36 minutes).

## No Data

Any part of a chart with nothing to show (before the readings start,
while Proccoli wasn't running, or where a reading is missing) is marked;
hover over it to see when that was ("No Data (from 30 - 15 seconds
ago)"). Preferences → *Appearance* → *No Data* chooses how: *Striped*
(the default: gray diagonal stripes), *Labelled* (a dotted bar with that
text on it where there's room) or *Hidden* (not marked). A gap is never
drawn as zero.

| | Light | Dark |
|---|---|---|
| *Striped* | ![No Data, striped (light)](../screenshots/no-data-striped-light.png) | ![No Data, striped (dark)](../screenshots/no-data-striped-dark.png) |
| *Labelled* | ![No Data, labelled (light)](../screenshots/no-data-labelled-light.png) | ![No Data, labelled (dark)](../screenshots/no-data-labelled-dark.png) |

## How Proccoli reads and records

A small helper, `proccoli`, takes every reading and keeps the history,
from when you log in, window or not; the window shows what it sends and
reads nothing itself. It's on for everyone once installed, and opening
Proccoli starts it if it isn't running. *Start at Boot* (Preferences →
*Recording*) also has it record before you log in and after you log out;
the first time Proccoli opens with it off, it asks once whether to turn
it on (for your account only). If the window stops getting readings, a
banner above the pages says so, with *Try Again*.

It has no window, so it never asks for a password itself: for Intel GPU
*Details*, which need one, Proccoli's window asks when you click
*Authenticate* on the GPU page (or at start-up), starts `intel_gpu_top`
and hands it to the recorder, which records its readings from then on,
even after the window closes, until you log out or change its update
interval. It uses about 35 MiB of memory and around 1 % of one processor
core. On the *Apps* page it counts as part of Proccoli; on *Processes*
it's `proccoli`. *Recording* in Preferences says since when.

From a terminal: `proccoli --status` says the same (and whether it
records from boot), `proccoli --watch` shows the readings, processes and
logs ([In a terminal](terminal.md)), and `proccoli --start-at-boot` or
`--no-start-at-boot` turns recording from boot on or off.

The history keeps every reading for a day (*Keep Every Reading For*),
then each minute's average, minimum and maximum for 30 days, then each
hour's for as long as there's room ([Files Proccoli
keeps](files-and-privacy.md#files-proccoli-keeps)).

## Exporting statistics

The logo → *Export Statistics…* (or Preferences → *Recording* →
*Export…*) asks *What to Export*: *This Session* (since Proccoli started;
the default), the *Last Hour*, *Last Day* or *Last Week*, or *All Saved
History*. It shows about how big that will be before you pick a folder,
and says so if the folder's disk hasn't room.

| Light | Dark |
|---|---|
| ![Export Statistics (light)](../screenshots/export-light.png) | ![Export Statistics (dark)](../screenshots/export-dark.png) |

Proccoli makes a new folder there
(`proccoli-statistics-20261124T101530Z`), so nothing is overwritten; the
toast shows its progress, and *Cancel* stops it and removes the folder.
It holds a CSV file per device, which opens in any spreadsheet: the
first column is the time in UTC (for example `2026-11-24T05:05:15.244Z`)
and the others name the reading and its unit (`usage_percent`,
`temperature_celsius`, `read_bytes_per_second`, `used_bytes`). Older
parts of the range are in `…-minutes.csv` and `…-hours.csv` files with
each minute's or hour's average, minimum and maximum, and no time is in
two files. With *All Saved History* you can also turn on *Include the
History Database* for a copy of the database file itself
(`history.sqlite3`), to query with your own tools.

`export.json` lists the range, the times Proccoli was running in it (gaps
between them are times it wasn't), the files, devices and units. It also
says what each device is (its description and the details its page lists
under *Properties*, such as the model, driver or capacity, and anything
that changed while it was recorded) and which computer, operating
system, kernel and Proccoli version the readings came from. `devices.csv`
has the same device details for a spreadsheet, one row per detail. The
computer's name is never included, and neither are network cards'
hardware addresses unless you turn on Preferences → *Recording* →
*Include Hardware Addresses*.
