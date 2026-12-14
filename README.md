# PeaSee program library

PeaSee explains what's running on a Windows PC in plain English. This repository holds what it knows.

| File | What it is |
|---|---|
| `library.json` | The main library, reviewed by hand. |
| `additions.json` | Programs researched automatically from what PeaSee users chose to send. Created by the daily research task. |
| `peasee.json` | Small settings PeaSee reads, such as where "Help PeaSee learn this one" sends to. |
| `research-log.json` | Which submitted programs the daily task has already handled. |
| `tools/validate_additions.py` | The safety check every automatic entry must pass before it's published. |

- Each copy of PeaSee downloads these files at most once a day. Nothing about the PC is sent: they are plain file downloads.
- A newer file is only used if its `version` number is higher than the one PeaSee already has.
- Automatic entries can explain a program and say whether it's needed, but can never say a program "can go", change settings or open anything. PeaSee enforces this again on every PC.
- For safety, PeaSee ignores registry changes in a downloaded `library.json` unless the library that shipped with the app has the exact same change.

To publish a hand-made update to the main library: edit `library.json`, raise `version` by one, and commit.
