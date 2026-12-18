# Problems

| Symptom | Fix |
|---|---|
| Last syllable is cut | `no_trim` on the last segment, and a later `to` |
| A cut clicks or sounds strange | move it to the nearest silence, or use `crossfade` inside a vowel |
| A word disappeared, or its ending is cut | run `check_words.py`; move the segment edge to the silence, lower `threshold_db` by 4, or raise `keep_s` to 0.15 |
| Voice sounds strange, "underwater" | noise reduction on a clean mic: set `"voice": {"denoise": false}` |
| Music too loud or too soft | `music.speech_db` and `pause_db` (default -26 and -19); 3 dB is a clear step |
| "music is shorter than the video" | it loops with a crossfade; choose a longer track if the loop is audible |
| Japanese in a caption shows boxes | the caption font has no Japanese: it switches to Noto Sans JP by itself; if not, run `setup_assets.py` |
| Story jumps | a connecting line is missing: go back to step 4 |
| Colours look washed out | HDR video: convert to SDR or record with HDR off |
| Voice sounds slightly metallic | this FFmpeg has no `rubberband` filter; set `speed` to 1.1 |
| "NOTE: caption too long" | split it in two captions |
| Text covered by a button | check `--guides`; see safe-areas.md |
| Render is slow | normal: about 1 to 3 minutes for a 1-minute Reel |
| A download fails in Setup | run `setup_assets.py` again: it only gets what is missing. Without the music file, set `"music": false` |
| First transcription is slow | it is downloading the speech model ([faster-whisper](https://github.com/SYSTRAN/faster-whisper)), only once |
