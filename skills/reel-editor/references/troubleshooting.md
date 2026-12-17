# Problems

| Symptom | Fix |
|---|---|
| Last syllable is cut | `no_trim` on the last segment, and a later `to` |
| A cut clicks or sounds strange | move it to the nearest silence, or use `crossfade` inside a vowel |
| A word disappeared | lower `threshold_db` by 4, or raise `keep_s` to 0.12 |
| Story jumps | a connecting line is missing: go back to step 4 |
| Colours look washed out | HDR video: convert to SDR or record with HDR off |
| Voice sounds slightly metallic | this FFmpeg has no `rubberband` filter; set `speed` to 1.1 |
| "NOTE: caption too long" | split it in two captions |
| Text covered by a button | check `--guides`; see safe-areas.md |
| Render is slow | normal: about 1 to 3 minutes for a 1-minute Reel |
| A download fails in Setup | run `setup_assets.py` again: it only gets what is missing. Without the music file, set `"music": false` |
| First transcription is slow | it is downloading the speech model ([faster-whisper](https://github.com/SYSTRAN/faster-whisper)), only once |
