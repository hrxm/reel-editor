# Preferences: ask, do not assume

The look belongs to the user. The first time they use the kit, or when they say "change my settings", ask the questions below, at most four at a time, with the first option as the suggested one. If they say "you choose", use the first options. Save the answers in `~/.reel-editor/settings.json`; every video uses them, and a plan can override any of them.

| Question | Options | Setting |
|---|---|---|
| Where do you post? | **Instagram Reels** · TikTok · YouTube Shorts (see safe-areas.md) | `platform` |
| Title font? | **Bowlby One** (heavy, playful) · **Anton** (tall, narrow) · **Archivo Black** (clean) · their own file | `fonts.title`, `title_size` |
| Caption font? | **Commissioner** (soft) · **Montserrat** (wide, modern) · **Figtree** (simple) · **Noto Sans JP** (needed for Japanese) · their own file | `fonts.caption` |
| Title straight or tilted? | slightly tilted: 1.7 · straight: 0 | `title_tilt` |
| Highlight colour? | yellow · white · their brand colour | `highlight_color` |
| Brightness? | original: 0 · a little: 10 · clearly brighter: 20 | `brightness` |
| Pace? | natural: 1.1 · lively: 1.2 · fast: 1.3 | `speed` |
| Music? | the kit's example track · their own file · another free track you find ([rights](rights.md)) · none | `music` |
| Music volume? | soft: -26 / -19 · louder: -19 / -12 (under speech / in pauses) | `music.speech_db`, `music.pause_db` |
| Sound effects and opening punch? | yes · no | `sound_effects`, `opening_punch` |

For fonts, colour and brightness, words are not enough: render the same test still with each option and let them choose by looking.

| Title font | File | `title_size` |
|---|---|---|
| Bowlby One | `fonts/BowlbyOne-Regular.ttf` | 62 |
| Anton | `fonts/Anton-Regular.ttf` | 84 |
| Archivo Black | `fonts/ArchivoBlack-Regular.ttf` | 64 |

Caption files: `fonts/Commissioner.ttf`, `fonts/Montserrat.ttf`, `fonts/Figtree.ttf`, `fonts/NotoSansJP.ttf`. Bowlby One, Anton and Archivo Black have no Japanese characters: for a Japanese title use Noto Sans JP too.
