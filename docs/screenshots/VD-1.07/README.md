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
| `07-session-detail-recovering-{light,dark}.png` | same, stub `recovering`, scrolled | **Transcribing…** pill, "The recording is being transcribed again.", no button. Reached by the stub's scenario; the real tap is `23` to `25`. |
| `08-session-detail-sibling-{light,dark}.png` | same, stub `sibling`, scrolled | Another segment is transcribing, so **Retry transcription** is disabled with "Another recording of this session is being transcribed." |
| `09-session-detail-audio-gone-{light,dark}.png` | same, stub `audio-gone`, scrolled | **Failed** with "The recording is no longer on the server." and no button. |
| `10-segment-playing-{light,dark}.png` | session detail, first segment playing | Pause glyph on the disc, scrubber `0:00 … 0:09`. |
| `11-segment-paused-{light,dark}.png` | same, paused | Play glyph again, scrubber stays at the stopped time (`0:04` dark, `0:01` light). |
| `12-note-playing-{light,dark}.png` | session detail, NOTES row playing | Orange pause glyph and scrubber `0:00 … 0:08`; the segment's scrubber closed when the note started. |
| `13-segment-swipe-delete-{light,dark}.png` | session detail, a segment row swiped left | The delete action. Light: a dark disc with a white trash glyph. Dark: a white disc with no visible glyph. |
| `14-segment-delete-confirm-{light,dark}.png` | same, after tapping delete | "Delete recording?" / "The audio is removed from this phone. This cannot be undone." with **Delete permanently** only. Cancelled by tapping outside. |
| `15-share-error-dark.png` | session detail, after **Share audio** | A red raw line at the very bottom of the list: "The operation couldn't be completed. (com.apple.coreaudio.avfaudio error 560226676.)". Dark only. It comes from the checked-in 16 kHz tones, which the merge cannot encode (see `27`); the sessions in `28` and `33` share fine at 44.1 kHz. |
| `16-note-detail-{light,dark}.png` | History → voice note | Title "Note", date and time, Duration / Language / Size tiles, one "Note recording" row under **SECTIONS**, SEED-ID, **Share audio**. |
| `17-note-share-sheet-dark.png` | note detail → **Share audio** | The iOS share sheet with the staged file `voicediary-note-note-2026…`. Dark only. |
| `18-list-swipe-delete-{light,dark}.png` | History list, session row swiped left | Same delete disc as 13. |
| `19-list-delete-confirm-{light,dark}.png` | same, after tapping delete | "Delete recording?" / "Audio and transcript are removed from this phone. This cannot be undone." Cancelled by tapping outside. |
| `20-session-detail-whisper-down-{light,dark}.png` | session detail, stub `recoverable` + `/health=unhealthy`, scrolled | **Retry transcription** disabled with "Whisper isn't reachable right now." |
| `21-session-detail-no-manifest-{light,dark}.png` | History → older session without a manifest | Title **Section 1** with only the length, no status pill, no transcript, 0 events. |
| `22-session-detail-offline-{light,dark}.png` | session detail with the stub stopped | The same **Unknown** pills as 04: an unreachable server reads like a pending read. |
| `23-retry-before-tap-{light,dark}.png` | session detail, stub `recoverable`, scrolled | The failed row with **Retry transcription** enabled, just before the tap. |
| `24-retry-after-tap-{light,dark}.png` | same, right after a real tap on the button | The pill reads **Transcribing…**, the body "The recording is being transcribed again.", and the button and failure text are gone; the rows below move up. The stub log shows `POST …/segments/s02/retry-transcription` answered 202. |
| `25-retry-polled-{light,dark}.png` | same, a few seconds later | Unchanged: the 3-second status reads return the stub's `recovering` answer. The stub never finishes the attempt, so Processed, Processing or Failed again after a retry is not shown. |
| `26-note-multipart-{light,dark}.png` | History → two-part voice note | Title "Note", Duration 16 s, rows **Part 1** and **Part 2** each with its own length and transcript under the **SECTIONS** header, SEED-ID, **Share audio**. |
| `27-share-multipart-error-{light,dark}.png` | same, after **Share audio** with 16 kHz parts | The same raw avfaudio error line under the SEED-ID. The two parts were the checked-in 16 kHz tone; the merge asks the encoder for 64 kbps at the source rate and the encoder refuses (reproduced on the host, see below). |
| `28-share-session-preparing-{light,dark}.png` | session detail (two 15-minute segments at 44.1 kHz), after **Share audio** | The button is disabled and reads a spinner and **Preparing audio…**, for about 15 s. |
| `29-share-session-sheet-{light,dark}.png` | same, when the merge is done | The iOS share sheet with the merged file `voicediary-2026-10-26T18-…`, Audio Recording, 12.2 MB. |
| `30-share-no-audio-{light,dark}.png` | session detail, audio file removed on the host while the screen was open, then **Share audio** | Red "No audio files left." under the SESSION-ID; the row **Section 1** is still listed. |
| `31-delete-failed-{light,dark}.png` | History list, after confirming delete on a session whose folder was removed on the host | Red "Delete failed: “2026-10-28T18-15-00Z” couldn't be removed." at the bottom, over the tab bar. In dark, right after the failure, the row is still listed. The light shot was retaken later, after opening other screens and returning to the list, which reloads it on appear (`VerlaufView.swift:65`); the reload no longer found the folder, so the row was gone while the red line stayed (a failed delete never reloads, `VerlaufView.swift:138`). |
| `32-share-multipart-sheet-{light,dark}.png` | two-part note with 44.1 kHz parts, after **Share audio** | The share sheet with the merged `voicediary-note-2026-10-3…`, 142 KB. The merge took under a second, so there was no spinner to catch. |
| `33-share-session-titled-{preparing-dark,sheet-light,sheet-dark}.png` | the Oct 30 session (spoken title "Fixture standup", 44.1 kHz segments), after **Share audio** | Dark: **Preparing audio…** then the share sheet with a 179 KB merged file (180 KB in light). Light: the sheet only; the merge finished before the first light shot. The status pills behind the spinner read Transcribing… because the stub was still on `recovering` from `24`. |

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
- Captures `23` to `33` were taken in a second run, on a new simulator, rebuilt from the same unmodified
  `125630c` tree, with these extra synthetic fixtures (container only, nothing committed):
  a two-part note `2026-10-31T09-00-00Z` (`audio.m4a`, `audio_002.m4a`, a `chunks` array in
  `metadata.json`); a manifest-less session `2026-10-26T18-15-00Z` with two 15-minute tones
  (6 MB each); a manifest-less session `2026-10-27T18-15-00Z` with one tone, whose audio file was
  then removed with `rm` on the host (`30`); and a manifest-less session `2026-10-28T18-15-00Z`
  whose folder was removed on the host before its row was deleted (`31`).
- **Sample rate.** The checked-in tones are 16 kHz AAC. The share merge writes 64 kbps AAC at the
  source's rate, and that is not encodable at 16 kHz: `swift` on the host reproduces
  `AudioConverterSetProperty(kAudioConverterEncodeBitRate)` error 560226676 for 16 kHz at 64 kbps,
  and the app log shows the same call failing (both were run on this Mac and are not in the repo).
  The phone's own recordings are never that low: `AudioEngine.swift:375` clamps the writer to the
  input rate when that is 44.1 kHz or more and to 48 kHz otherwise, with a comment that the encoder
  fails below 44.1 kHz, and both the walkthrough and the voice-note coordinators record through
  `AudioEngine`. That is source reading, not a device recording. So for `28`, `29`, `32`
  and `33` the tones were regenerated at 44.1 kHz and 64 kbps with a scratch Swift script that is
  not in the repo (an `AVAudioFile` writer, the same settings as `M4AWriter`). The main session's
  and the multi-part note's files were swapped for 44.1 kHz ones only after `27` was taken, so
  `27` (and `15`, from the first round, which used the 16 kHz main session) show the 16 kHz
  failure as it happened.
- The segment statuses come from the stub, not from a real server: its `ok` answer marks both
  segments **Failed** (`whisper_timeout` and no code); `pending`, `recoverable`, `recovering`,
  `sibling` and `audio-gone` are its other scenarios; `/health=unhealthy` is its Whisper-down
  answer. `22` stopped the stub.
- The server was saved with the stub URL `http://127.0.0.1:8791` and a dummy token during the
  first-run screens; the notification and speech prompts were answered **Allow**; the microphone
  was pre-granted with `simctl privacy`.

## Not captured, and why

Each item names what was missing, why, and the check an operator can still run.

- **The end of a retry.** `24` and `25` are the real tap, but the stub answers `recovering`
  forever, so the row never reaches Processed, Processing or Failed again, and the 3-second poll
  ending cannot be seen. Operator check: on a device against the real server, with a failed
  segment whose Whisper is up, tap **Retry transcription** and watch the row until the attempt
  ends.
- **"Preparing audio…" for a note.** A note merges in well under a second (`32`) and a
  single-segment copy is instant on APFS, so the label was not on screen for any screenshot.
  It was captured for a long session (`28`) and once for the titled session (`33`, dark).
  Operator check: seed two multi-minute 44.1 kHz parts into a note (as was done for the session in
  `28`) and tap **Share audio** on it.
- **The titled session's spinner in light.** The merge finished before the first shot; only the
  share sheet (`33`) is there in light. Operator check: repeat with a long titled session.
- **"No audio files left." on a multi-part note, and deleting one Part.** Both exist in the source
  (`VerlaufView.swift:924`, `SessionMutations.swift:68`) and were not driven; the two-part note was
  used for the share captures. Operator check: remove both chunk files of the two-part note on the
  host with the note's detail screen open, tap **Share audio**; and, on a fresh two-part note, swipe
  one **Part** row, confirm, and see that the other part and the note stay.
- **A failed delete through a real permission error.** `31` was reached by removing the session's
  folder on the host, which makes the delete throw. Making the `sessions` folder read-only with
  `chmod` was the first plan, and the node refused `chmod`. Operator check: on a device, or on the
  simulator with a read-only `sessions` folder, delete a row and confirm the same red line.
- **Share of 16 kHz recordings on a device.** Not applicable, since neither recorder path writes
  16 kHz (see the sample-rate note); listed so nobody reads `15` and `27` as a device result.
  Operator check: share a multi-segment session and a multi-part note recorded on the phone.
- **Edge-swipe back.** Two edge swipes sent with `idb` (from x = 2 and from x = 0) did not pop the
  detail screen. Whether a finger would is not established here: `idb` may not trigger the system
  gesture. Tapping the active **History** tab did pop the stack to the list. Operator check: on a
  device, swipe from the left edge on a session detail screen.
- **Pull to refresh.** Not driven (`.refreshable` is on the outer view, `VerlaufView.swift:66`).
  Operator check: with a row on screen, record a note elsewhere, pull the History list down.
- **German.** The app is German-primary (the tab reads "Verlauf"); only English was captured, and
  no German screenshot was attempted. Operator check: More → Language → Deutsch, then repeat steps
  1 to 3 of the report.
- **Dark-only captures.** `15`, `17` and `33-share-session-titled-preparing` have no counterpart in
  the other appearance.

## Environment notes

- A screenshot taken straight after `simctl ui … appearance` shows the old appearance fading, with
  a grey wash and a wrong status bar; each capture here waited for two or three `idb describe-all`
  reads first, and the ones that still showed it were retaken.
- Cold launch and the first screens took 15 to 25 s before labels appeared in the `idb` tree.
