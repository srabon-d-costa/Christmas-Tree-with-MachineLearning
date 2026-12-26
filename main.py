import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
from functools import lru_cache
from math import sin, cos, pi
import numpy as np
import pygame as pg
from music import TRACK, analyze, sample

W, H = 1080, 760
GOLD = (255, 175, 61)
ICE = (75, 213, 255)
ROSE = (255, 49, 94)


@lru_cache(maxsize=256)
def glow(radius, color):
    v = np.linspace(-1, 1, 2*radius+1, dtype=np.float32)
    d = v[:, None]**2 + v**2
    light = np.exp(-5*d)*.19 + np.exp(-28*d)*.45 + np.exp(-215*d)*1.9
    pixels = light[..., None]*color + 170*np.exp(-390*d[..., None])
    return pg.surfarray.make_surface(pixels.clip(0, 255).astype('uint8')).convert()


def shine(screen, x, y, r, color):
    screen.blit(glow(r, color), (x-r, y-r), special_flags=pg.BLEND_ADD)


def sky():
    rng = np.random.default_rng(19)
    x, y = np.mgrid[-1:1:complex(W), 0:1:complex(H)]
    mist = np.exp(-2*x*x - 6*(y-.68)**2)
    rgb = [4, 7, 24] + mist[..., None]*[8, 50, 68]
    bg = pg.surfarray.make_surface(rgb.astype('uint8')).convert()
    for _ in range(450):
        pos = rng.integers([W, H-110])
        bg.set_at(pos, (92, 145, 188))
        if rng.random() < .06:
            shine(bg, *pos, 6, (70, 110, 160))
    for layer, col in enumerate([(13, 40, 63), (8, 26, 46), (5, 15, 32)]):
        for i in range(-25, W+25, 5+layer*3):
            u = abs(i-W/2)/(W/2)
            base = int(693+layer*18-u*(125-layer*48)+20*sin(i/65+layer))
            h = int(rng.uniform(30, 95+layer*65) * (.35+u))
            pg.draw.rect(bg, col, (i, base, 15, H))
            for j in range(5):
                b = base-h+j*h*.16
                w = (.045+.036*j)*h
                pg.draw.polygon(bg, col, [(i,b),(i-w,b+.41*h),(i+w,b+.41*h)])
    for r in range(295, 0, -2):
        a = (1-r/295)**2
        pg.draw.ellipse(bg, (5+15*a, 15+75*a, 32+79*a),
                        (540-r, 662-r*.16, 2*r, r*.32))
    return bg


def geometry(rng):
    # Downward sweeping boughs with smaller needle sprays in cylindrical coordinates.
    cloud, lamps = [], []
    for level in range(16):
        t = (level+1)/16
        count = int(10+32*t)
        for j in range(count):
            theta = 2*pi*j/count + level*2.4 + rng.uniform(-.04,.04)
            length = (16+185*t)*rng.uniform(.87,1.08)
            s = rng.random(int(45+85*t))**.65
            side = rng.normal(size=len(s))
            radius = s*length
            angle = theta + side*.065 + .12*s
            y = 97+487*t + (40+52*t)*(s-.32*s**5) + rng.normal(0,5,len(s))-abs(side)*4
            cloud.append(np.column_stack((angle, radius, y, s, rng.random(len(s)))))
            if rng.random() < .29:
                lamps.append((theta+.12, length, 97+487*t+.68*(40+52*t), rng.random()))
    # A gold double strand wraps around the branches.
    u = np.linspace(.025, 1, 960)
    theta = 2*pi*6.4*u
    garland = np.column_stack((theta, 20+205*u, 119+509*u+7*np.sin(theta*3)))
    return np.vstack(cloud).T, np.array(lamps).T, garland.T


def project(theta, radius, y, rotation):
    z = radius*np.cos(theta+rotation)
    scale = 1450/(1450-z)
    return (540+radius*np.sin(theta+rotation)*scale).astype(int), (
        385+(y-385)*scale).astype(int), z


def topper(screen, time, pulse):
    shine(screen, 540, 100, int(90+22*pulse), GOLD)
    points = []
    for i in range(10):
        a = pi*i/5 + .08*sin(time)
        r = (33 if i%2 == 0 else 14)*(1+.08*pulse)
        points.append((540+r*sin(a), 100-r*cos(a)))
    for i, p in enumerate(points):
        pg.draw.polygon(screen, (255, 245, 172) if i%2 else (255, 171, 39),
                        [p, points[i-1], (540,100)])
    shine(screen,540,100,26,(255,220,118))


class Scene:
    def __init__(self):
        rng = np.random.default_rng(25)
        self.bg = sky()
        self.cloud, self.lamps, self.garland = geometry(rng)
        self.snow = rng.random((440, 4))
        self.font = pg.font.Font(None, 20)

    def draw(self, screen, time, rotation, cue, snow=True, status=""):
        frost, gold, rose, pulse = cue
        screen.blit(self.bg, (0,0))
        if snow:
            for x, y, size, wind in self.snow:
                px = (x*W + 24*sin(time*.55+10*y) + time*wind*8)%W
                py = (y*H + time*(12+size**2*58))%H
                pg.draw.circle(screen, (84+145*size, 123+115*size, 165+90*size),
                               (px,py), 1+int(size**5*3))
        for r in (182, 214, 241):
            pg.draw.ellipse(screen, (41,88,103), (540-r,664-r*.13,2*r,.26*r),1)
        for i in range(48):
            a = i*pi/24+time*.1
            shine(screen,540+214*cos(a),664+28*sin(a), 7, GOLD if i%4==0 else ICE)
        pg.draw.rect(screen,(70,42,30),(526,635,28,29))
        theta, radius, y, s, seed = self.cloud
        x, py, z = project(theta, radius, y, rotation)
        shimmer = .5+.5*np.sin(seed*153+time*2.3)
        value = (.16+.84*s**2)*(.4+.6*seed)*(.6+.4*np.cos(theta+rotation))
        value *= .74+.44*shimmer+.28*pulse
        rgb = value[:,None]*[48,230,175] + [1,20,26]
        rgb[seed>.96] *= [3,1.3,1.55]
        pixels = pg.surfarray.pixels3d(screen)
        colors = rgb.clip(0,255).astype("uint8")
        for dx, dy in [(1,1),(0,1),(1,0),(0,0)]:
            pixels[x+dx,py+dy] = colors
        del pixels
        a, r, y = self.garland
        gx, gy, gz = project(a, r, y, rotation)
        for i in np.flatnonzero(gz > -r*.18):
            pg.draw.circle(screen,(255,189,81),(gx[i],gy[i]), 2 if i%3==0 else 1)
            if i%6 == 0:
                shine(screen,gx[i],gy[i],9+int(5*pulse),GOLD)
            pg.draw.circle(screen,(245,133,54),(gx[i],gy[i]+5),1)
        a, r, y, seed = self.lamps
        lx, ly, lz = project(a,r,y,rotation)
        accent = tuple(int(v) for v in np.round(
            (np.array(ICE)*frost+np.array(GOLD)*gold+np.array(ROSE)*rose)/32).clip(0,7)*32)
        for i in np.flatnonzero(lz > -r*.22):
            color = [ROSE, ICE, GOLD, accent, accent][i%5]
            wave = sin(y[i]*.045+time*(2+rose)+seed[i]*3)
            size = int(14+seed[i]*12+wave*5+pulse*9)
            shine(screen,lx[i],ly[i],size,color)
            if i%5==0:
                pg.draw.circle(screen,color,(lx[i],ly[i]),7)
                pg.draw.circle(screen,(255,250,224),(lx[i]-2,ly[i]-2),2)
        topper(screen,time,pulse)
        if status:
            label = self.font.render(status,True,(155,190,211))
            screen.blit(label, label.get_rect(center=(540,732)))


def main():
    pg.display.init()
    pg.font.init()
    pg.display.set_caption("Frostlight   /   Christmas in 3D")
    window = pg.display.set_mode((W,H), pg.RESIZABLE)
    screen = pg.Surface((W,H)).convert()
    scene = Scene()
    cues = analyze()
    music = pg.mixer.music
    try:
        pg.mixer.init(48000, -16, 2, 1024)
        music.load(str(TRACK))
        music.set_volume(.65)
        music.play(-1)
        sound = True
    except pg.error as error:
        print("Audio unavailable:", error)
        sound = False
    clock = pg.time.Clock()
    angle = elapsed = 0
    running = auto = snow = hints = True
    muted = False
    while running:
        dt = clock.tick(60)/1000
        elapsed += dt
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            elif event.type == pg.MOUSEMOTION and event.buttons[0]:
                angle += event.rel[0]*.009
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    running = False
                elif event.key == pg.K_SPACE:
                    auto = not auto
                elif event.key == pg.K_s:
                    snow = not snow
                elif event.key == pg.K_h:
                    hints = not hints
                elif event.key == pg.K_m and sound:
                    muted = not muted
                    music.set_volume(0 if muted else .65)
        if auto and not pg.mouse.get_pressed()[0]:
            angle += dt*.19
        t = music.get_pos()/1000 if sound else elapsed
        audio = ("M  Unmute" if muted else "M  Mute") if sound else "Audio unavailable"
        status = f"Drag to rotate      /      Space  Spin      /      S  Snow      /      {audio}      /      H  Hide"
        scene.draw(screen,elapsed,angle,sample(cues,t),snow,status if hints else "")
        area = screen.get_rect().fit(window.get_rect())
        window.fill((4,7,24))
        window.blit(screen if area.size == screen.get_size() else
                    pg.transform.scale(screen,area.size), area)
        pg.display.flip()
    pg.quit()


if __name__ == "__main__":
    main()
