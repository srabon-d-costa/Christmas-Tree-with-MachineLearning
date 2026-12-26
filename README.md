# Frostlight

A 3D Christmas tree made of thousands of glowing points. The original 40-second instrumental Snowfall starts automatically and repeats. Everything runs locally after setup.

## Launch

Extract the entire ZIP. Open the Frostlight folder in VS Code and choose Terminal > New Terminal. Use desktop Python 3.11 or 3.12. In Windows PowerShell run

    py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe main.py

On macOS or Linux run

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python main.py

Only the last line is needed next time. Keep Snowfall.wav beside main.py. If the window reports audio unavailable, connect an output device, check the default system output and relaunch. The animation can also run silently.

## Controls

Drag horizontally to turn the tree. Space switches automatic rotation on or off. M toggles sound while keeping the lights synchronized. S toggles snow. H hides or shows the hints. Escape exits.

## Machine learning

At startup music.py splits the recording into 400 windows, each 100 milliseconds long. It measures RMS loudness and Fourier power in three frequency bands. It smooths and standardizes these four features and fits a three-cluster K-means model from scratch using NumPy. Each window is assigned to the closest centroid, then each centroid moves to its members' mean until convergence or 60 iterations.

The app orders clusters by loudness and assigns ice blue, gold and rose accents. The names and colors are artistic choices. The model learns the groups without labeled examples. The star's pulse uses RMS directly. main.py rotates the branches, bulbs and garland around a vertical axis and projects their 3D coordinates onto a Pygame surface.

Run music.py with the same Python interpreter to see seconds per state. Run test_app.py for a headless check of the bundled track, cue wrapping, playback and controls. For an experiment, substitute your own stereo 16-bit PCM WAV and compare the cluster durations. The tests assume the original 40-second track.
