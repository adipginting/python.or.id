# Standalone examples

## Offline HTML prototype

Run these commands from `extras/offline/`.

Open `Python-ID.html` in a browser. No installation and no network required
to browse the demo (external sources naturally need a connection). This version
uses a small JavaScript router and filters for the self-contained file. It
includes Home, Events, Event Detail, Local Groups, Archive, Learning,
Contribution and Code of Conduct placeholders. The catalog uses fictional
events, groups, and archive entries, including an unscheduled proposal.

To edit the separate HTML/CSS/JS/fixture files and rebuild:

```sh
uv run --no-project python html-source/build.py
```

The [GitOps guide](../k8s/README.md) covers deployment of the offline prototype.
