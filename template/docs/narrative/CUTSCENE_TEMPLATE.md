# Cutscene ID and title

A cutscene spans separate cards: script and beats (`narrative`, writer), assets (`asset`, modeler) and engine work (developer). The writer copies this file to `docs/narrative/<card ID>.md` on the narrative card. Later cards cite it.

- **Purpose and trigger** — why it plays, what starts it, GDD citations and story variables read.
- **Beats** — numbered beats with speaker, line IDs, intended duration and camera or staging notes.
- **Skip and resume** — where a skip lands, which variables it still sets and what a save during the scene restores.
- **Subtitles** — speaker labels, the reading speed from the GDD, and the longest line against it.
- **Asset needs** — characters, props and animations, each to be delivered by an `asset` card.
- **Engine needs** — events, hooks and timing the developer implements on a card that depends on this one.
- **Voice-over** — line IDs to record. Recording scripts and subtitle timing files are later work unless the plan says otherwise.
