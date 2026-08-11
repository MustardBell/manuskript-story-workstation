# Manuskript Story Workstation

A dockable first-party plugin for the Manuskript fork maintained by
MustardBell. It presents core's deterministic story capabilities without
importing internal models or owning a second story database.

The tabs cover partial chronology, evidence-backed continuity rules,
structural queries, a source-owned obligation ledger, deterministic prose
observations, and per-document revision passes. Unknown chronology remains
unknown; prose analysis reports evidence rather than scores.

## Installation

Clone this repository into a Manuskript plugin search directory, for example:

```text
~/.local/share/manuskript/manuskript/plugins/story_workstation
```

The plugin requires Manuskript Plugin API 1 plus the story capabilities first
published by the MustardBell fork's architectural-principles work. Upstream
Manuskript releases that do not yet publish those capabilities will mark it
incompatible rather than loading it partially.

The plugin contains only presentation and interaction code. Story assertions,
timeline state, rules, workflow metadata, and analysis algorithms remain in
the host's published capability services.
