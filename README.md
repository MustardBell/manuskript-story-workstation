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

The plugin targets stable Manuskript Plugin API 1 and project format 2; later
project formats are tentatively allowed until they can be tested. It also
requires the story capabilities published by the MustardBell fork. A host or
project that does not provide the declared API, format, or capabilities marks
the plugin incompatible or unsatisfied rather than loading it partially.

The plugin contains only presentation and interaction code. Story assertions,
timeline state, rules, workflow metadata, and analysis algorithms remain in
the host's published capability services.
