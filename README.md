<h1 align="center">Merry Christmas</h1>

<p align="center"><strong>A 3D Christmas tree that changes color with the music</strong></p>
<p align="center">Python · Pygame CE · NumPy · K-means clustering</p>

![Frostlight in a snowy forest, with a glowing star and gold garland winding around a turquoise tree](assets/frostlight.png)

Frostlight builds a rotating Christmas tree from **42,370 points** and lights it with **117 ornaments**. As the original instrumental [Snowfall](Snowfall.wav) plays, a K-means model groups similar moments in the music. Those groups control the frost-blue, gold and rose accents, while the star pulses with the volume.

Drag the tree to see the spiral garland from another angle, or press **H** to hide the controls and let the animation run. The soundtrack starts automatically, loops every 40 seconds and works offline after setup.

## Quick start

Install Python 3.12 or 3.14 and Git. Open a terminal and clone the repository.

```bash
git clone https://github.com/srabon-d-costa/Christmas-Tree-with-MachineLearning.git
cd Christmas-Tree-with-MachineLearning
```

If you already have the project, open the folder containing `main.py` and start here.

### Windows · PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### macOS and Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

For future launches, run only the last command for your platform. Keep `Snowfall.wav` beside `main.py`. If no audio device is available, the animation runs silently.

## Controls

| Input | Action |
| --- | --- |
| Left-click and drag horizontally | Rotate the tree by hand |
| Space | Pause or resume automatic rotation |
| M | Mute or unmute while keeping the lights in sync |
| S | Toggle snowfall |
| H | Show or hide the controls |
| Esc | Close the app |

## How the music becomes light

![Timeline of the 40-second soundtrack. Bar height shows the audio pulse and color shows the dominant lighting state.](assets/timeline.svg)

Each bar represents **100 milliseconds** of *Snowfall*. Taller bars indicate a stronger audio pulse. The dominant accent is frost blue for 18.8 seconds, gold for 9.9 seconds and rose for 11.3 seconds.

1. **Measure the sound.** [music.py](music.py) converts stereo audio to mono and splits it into 400 windows. For each window it measures RMS amplitude and spectral power in three bands from 30–220 Hz, 220–2,000 Hz and 2,000–12,000 Hz.
2. **Learn three groups.** The program smooths and standardizes the four features, then fits K-means from scratch in NumPy. It assigns windows to the nearest centroid and updates the centroids until they stabilize or 60 iterations pass.
3. **Choose the accents.** The model learns which windows sound similar. The app ranks the clusters by loudness and assigns frost blue, gold and rose in that order. It blends neighboring cues to smooth the transitions.
4. **Render the scene.** [main.py](main.py) reads the playback position, rotates the branches and ornaments in 3D, then projects them onto a Pygame surface. The star responds directly to the audio pulse.

## Reproduce the results

Run these commands with the virtual environment's Python interpreter. On Windows, replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`.

```bash
.venv/bin/python music.py
.venv/bin/python test_app.py
```

The first command prints the duration of each dominant lighting state. The [smoke test](test_app.py) uses virtual display and audio devices to check cue values, loop continuity, autoplay and mute behavior with the bundled track.

**Try another track.** Back up `Snowfall.wav`, replace it with a stereo 16-bit PCM WAV of the same name, and restart the app. The model fits the new recording at launch. Restore the original before running the tests, which assume a 40-second loop.

---

Created by [srabon-d-costa](https://github.com/srabon-d-costa)
