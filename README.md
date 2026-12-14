# PeaSee program library

PeaSee explains what's running on a Windows PC in plain English. This repository holds its program library: `library.json`.

- Each copy of PeaSee downloads `library.json` from here at most once a day. Nothing about the PC is sent: it's a plain file download.
- A newer library is only used if its `version` number is higher than the one PeaSee already has.
- For safety, PeaSee ignores any registry changes in a downloaded library unless the library that shipped with the app has the exact same change, and only opens Windows' own settings pages.

To publish an update: edit `library.json`, raise `version` by one, and commit.
