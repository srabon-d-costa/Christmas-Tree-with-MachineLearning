import os
os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
from unittest.mock import patch
from main import pg, analyze, main, np, sample

cues = analyze()
assert np.isfinite(cues).all()
assert len(set(cues[:, :3].argmax(1))) == 3
assert np.allclose(sample(cues, 0), sample(cues, 40))
frames = 0


def events():
    global frames
    assert pg.mixer.music.get_busy()
    frames += 1
    if frames == 2:
        assert pg.mixer.music.get_volume() == 0
    if frames == 3:
        assert pg.mixer.music.get_volume() > 0
        return [pg.event.Event(pg.QUIT)]
    return [pg.event.Event(pg.KEYDOWN, key=k)
            for k in (pg.K_m, pg.K_s, pg.K_h, pg.K_SPACE)]


with patch.object(pg.event, "get", events):
    main()
assert frames == 3
print("Cue, autoplay and control smoke tests passed.")
