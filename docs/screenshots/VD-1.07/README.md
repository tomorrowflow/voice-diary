# VD-1.07 session-history baseline screenshots

Real screenshots of the running app (`xcrun simctl io … screenshot`) on a throwaway iPhone 17
simulator (iOS 27.2, Xcode 27.2), light and dark, English. Full size 1206 × 2622. Driven with
`idb` against `features/verify-ios/stub_server.py`, following `.claude/skills/verify-ios/SKILL.md`.
The app was the unmodified `125630c` build, ad hoc signed (`CODE_SIGN_IDENTITY=-`). The simulator,
stub and generated project were removed afterwards.

## Files

| File | Screen | What it shows |
|---|---|---|
| `01-history-empty-{light,dark}.png` | History tab, nothing recorded | "No sessions yet" / "Walkthrough and note recordings show up here." with no action. |
| `02-history-list-{light,dark}.png` | History tab, two day groups | **FRIDAY, OCTOBER 30** (the session and one voice note) and **THURSDAY, OCTOBER 29** (one voice note). |
| `03-session-detail-failed-{light,dark}.png` | History → session | Hero card, three stat tiles, **SECTIONS** with two **Failed** pills (stub `ok`: one with a code, one without), **Share audio**. |
| `04-session-detail-loading-{light,dark}.png` | History → session, status read pending | Both segment rows carry an **Unknown** pill while the status read is outstanding (stub answers after 40 s). |
| `05-session-detail-pending-{light,dark}.png` | same, stub `pending` | **Processing** pills, the amber title and the impact line "Analysis is delayed; your texts are saved." |
| `06-session-detail-recoverable-{light,dark}.png` | same, stub `recoverable`, scrolled | **Processed** and **Failed** rows; the failed one with the red body, the reason and **Retry transcription**; NOTES row and SESSION-ID footer below. |
| `07-session-detail-recovering-{light,dark}.png` | same, stub `recovering`, scrolled | **Transcribing…** pill, "The recording is being transcribed again.", no button. Reached by scenario, not by tapping the button. |
| `08-session-detail-sibling-{light,dark}.png` | same, stub `sibling`, scrolled | Another segment is transcribing, so **Retry transcription** is disabled with "Another recording of this session is being transcribed." |
| `09-session-detail-audio-gone-{light,dark}.png` | same, stub `audio-gone`, scrolled | **Failed** with "The recording is no longer on the server." and no button. |
| `10-segment-playing-{light,dark}.png` | session detail, first segment playing | Pause glyph on the disc, scrubber `0:00 … 0:09`. |
| `11-segment-paused-{light,dark}.png` | same, paused | Play glyph again, scrubber stays at the stopped time (`0:04` dark, `0:01` light). |
| `12-note-playing-{light,dark}.png` | session detail, NOTES row playing | Orange pause glyph and scrubber `0:00 … 0:08`; the segment's scrubber closed when the note started. |
| `13-segment-swipe-delete-{light,dark}.png` | session detail, a segment row swiped left | The delete action. Light: a dark disc with a white trash glyph. Dark: a white disc with no visible glyph. |
| `14-segment-delete-confirm-{light,dark}.png` | same, after tapping delete | "Delete recording?" / "The audio is removed from this phone. This cannot be undone." with **Delete permanently** only. Cancelled by tapping outside. |
| `15-share-error-dark.png` | session detail, after **Share audio** | A red raw line at the very bottom of the list: "The operation couldn't be completed. (com.apple.coreaudio.avfaudio error 560226676.)". Dark only. |
| `16-note-detail-{light,dark}.png` | History → voice note | Title "Note", date and time, Duration / Language / Size tiles, one "Note recording" row under **SECTIONS**, SEED-ID, **Share audio**. |
| `17-note-share-sheet-dark.png` | note detail → **Share audio** | The iOS share sheet with the staged file `voicediary-note-note-2026…`. Dark only. |
| `18-list-swipe-delete-{light,dark}.png` | History list, session row swiped left | Same delete disc as 13. |
| `19-list-delete-confirm-{light,dark}.png` | same, after tapping delete | "Delete recording?" / "Audio and transcript are removed from this phone. This cannot be undone." Cancelled by tapping outside. |
| `20-session-detail-whisper-down-{light,dark}.png` | session detail, stub `recoverable` + `/health=unhealthy`, scrolled | **Retry transcription** disabled with "Whisper isn't reachable right now." |
| `21-session-detail-no-manifest-{light,dark}.png` | History → older session without a manifest | Title **Section 1** with only the length, no status pill, no transcript, 0 events. |
| `22-session-detail-offline-{light,dark}.png` | session detail with the stub stopped | The same **Unknown** pills as 04: an unreachable server reads like a pending read. |

## What the fixtures are

- `02` to `22` show **seeded** data: the checked-in `retained-audio` fixture from
  `features/verify-ios/fixtures/` (session `2026-10-30T18-15-00Z` with `s01` "Fixture standup" and
  `s02` "Free reflection", note `2026-10-30T16-40-00Z`; synthetic tones, canned transcript "Synthetic
  tone fixture, no speech.", language `EN`). The app did not write them. They prove how History
  lists, opens and plays audio that is already on the phone, not that a recording produced it.
- Two more fixtures made for this run, by the same recipe: a second voice note
  `2026-10-29T08-05-00Z` (same tone, transcript "Second synthetic note from the day before, canned
  text.") for the second day group in `02`, and a session folder `2026-10-28T18-15-00Z` with only
  `segments/s01.m4a` and no `manifest.json` for `21`.
- The segment statuses come from the stub, not from a real server: its `ok` answer marks both
  segments **Failed** (`whisper_timeout` and no code); `pending`, `recoverable`, `recovering`,
  `sibling` and `audio-gone` are its other scenarios; `/health=unhealthy` is its Whisper-down
  answer. `22` stopped the stub.
- The server was saved with the stub URL `http://127.0.0.1:8791` and a dummy token during the
  first-run screens; the notification and speech prompts were answered **Allow**; the microphone
  was pre-granted with `simctl privacy`.

## Not captured, and why

- **Share audio on a session.** The merge for a session failed here with the error in `15`, so the
  share sheet and the "Preparing audio…" state for a session were not reached. The failure may be
  specific to the simulator (the merge adds spoken titles); it was not tried on a device. The note's
  share sheet (`17`) was reached; its "Preparing audio…" state was too short to catch.
- **"No audio files left."** and **"Delete failed: …"** were not triggered.
- **Tapping Retry transcription.** `07` is the stub's `recovering` answer, which is what the app
  shows after the tap; the tap itself was not driven.
- **A multi-chunk note ("Part 1", "Part 2").** The fixtures have one chunk.
- **Edge-swipe back.** Two edge swipes sent with `idb` (from x = 2 and from x = 0) did not pop the
  detail screen. Whether a finger would is not established here: `idb` may not trigger the system
  gesture. Tapping the active **History** tab did pop the stack to the list.
- **Pull to refresh.** Not driven.
- **German.** The app is German-primary (the tab reads "Verlauf"); only English was captured.
- **Dark share error (`15`) and share sheet (`17`) in light.** Not repeated.

## Environment notes

- A screenshot taken straight after `simctl ui … appearance` shows the old appearance fading, with
  a grey wash and a wrong status bar; each capture here waited for two or three `idb describe-all`
  reads first, and the ones that still showed it were retaken.
- Cold launch and the first screens took 15 to 25 s before labels appeared in the `idb` tree.
