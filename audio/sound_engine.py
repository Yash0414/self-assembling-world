"""Procedurally synthesised music and reactive sound effects."""
import math
import time
import wave
import numpy as np
import pygame
# ---------------------------------------------------------------- sound (all synthesised, no audio files)
RATE = 44100
SCALE = [0, 2, 4, 7, 9]                       # major pentatonic: any mix of notes sounds pleasant


def note(step):
    octave, degree = divmod(step, len(SCALE))
    return 220.0 * 2 ** ((octave * 12 + SCALE[degree]) / 12)


def times(seconds):
    return np.arange(int(RATE * seconds)) / RATE


def bell(freq, seconds, decay, volume):
    t = times(seconds)
    wave_ = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * decay)
             + 0.12 * np.sin(2 * np.pi * freq * 3.01 * t) * np.exp(-t * decay * 2))
    env = np.exp(-t * decay) * np.minimum(1, t / 0.004) * np.minimum(1, (seconds - t) / 0.03)
    return volume * wave_ * env


def mix_at(buffer, sound, seconds):
    a = int(seconds * RATE)
    n = min(len(sound), len(buffer) - a)
    if n > 0:
        buffer[a:a + n] += sound[:n]


def arpeggio(steps, gap, seconds, decay, volume):
    out = np.zeros(int(RATE * (gap * len(steps) + seconds)))
    for k, step in enumerate(steps):
        mix_at(out, bell(note(step), seconds, decay, volume), k * gap)
    return out


def noise_sweep(seconds, smooth, volume):
    """Filtered noise that swells and fades: water and wind."""
    raw = np.random.default_rng(3).uniform(-1, 1, int(RATE * seconds) + smooth)
    soft = np.convolve(raw, np.ones(smooth) / smooth, mode="valid")[:int(RATE * seconds)]
    return volume * soft / np.abs(soft).max() * np.sin(np.pi * np.linspace(0, 1, len(soft))) ** 2


def ambience(seconds=8.0):
    """An original, loopable ambient-electronic bed with pad, pluck and pulse layers."""
    count = int(RATE * seconds)
    t = np.arange(count, dtype=np.float32) / RATE
    out = np.zeros(count, dtype=np.float32)
    # D-major / B-minor colour palette; slow chord changes every two seconds.
    chords = ((146.83, 185.00, 220.00), (110.00, 146.83, 185.00),
              (123.47, 155.56, 185.00), (98.00, 123.47, 146.83))
    segment = seconds / len(chords)
    for index, chord in enumerate(chords):
        mask = (t >= index * segment) & (t < (index + 1) * segment)
        local = t[mask] - index * segment
        fade_in = np.minimum(1.0, local / 0.35)
        fade_out = np.minimum(1.0, (segment - local) / 0.45)
        env = np.minimum(fade_in, fade_out)
        layer = np.zeros(len(local), dtype=np.float32)
        for j, freq in enumerate(chord):
            layer += np.sin(2*np.pi*freq*local + j*0.13)
            layer += 0.22*np.sin(2*np.pi*(freq*2.003)*local + j*0.4)
        out[mask] += 0.025 * env * layer
    # Repeating pentatonic plucks and a restrained low pulse.
    beat = 60.0 / 96.0
    notes = (440.00, 493.88, 587.33, 659.25, 587.33, 493.88, 369.99, 440.00)
    for k, freq in enumerate(notes):
        when = k * beat
        length = int(0.42 * RATE)
        begin = int(when * RATE)
        if begin + length > count: continue
        local = np.arange(length, dtype=np.float32) / RATE
        pluck = (np.sin(2*np.pi*freq*local) + 0.24*np.sin(2*np.pi*freq*2.01*local)) * np.exp(-local*7.0)
        out[begin:begin+length] += 0.035 * pluck
    for k in range(int(seconds / beat)):
        begin = int(k * beat * RATE)
        length = min(int(0.16*RATE), count-begin)
        if length <= 0: continue
        local = np.arange(length, dtype=np.float32) / RATE
        pulse = np.sin(2*np.pi*(55 - 12*local)*local) * np.exp(-local*18)
        out[begin:begin+length] += 0.035 * pulse
    # Gentle fade at loop boundaries.
    edge = int(0.12 * RATE)
    out[:edge] *= np.linspace(0, 1, edge)
    out[-edge:] *= np.linspace(1, 0, edge)
    peak = max(float(np.max(np.abs(out))), 1e-6)
    return (out * min(1.0, 0.72 / peak)).astype(np.float32)


class Sounds:
    def __init__(self):
        self.cache, self.last, self.muted = {}, {}, False
        self.sound_cache = {}
        self.pad = ambience()
        self.live = pygame.mixer.get_init() is not None
        if self.live:
            pygame.mixer.set_num_channels(32)
            self.bed = self.to_pygame(self.pad).play(loops=-1)

    def clip(self, name, value):
        if name == "land":
            step, tall = value
            key = (name, step, tall)
            if key not in self.cache:
                self.cache[key] = (bell(note(step - 5), 0.6, 7, 0.20) if tall
                                   else bell(note(step), 0.28, 16, 0.14))
            return key, self.cache[key]
        if name not in self.cache:
            make = {
                "solved": lambda: arpeggio([5, 7, 9, 10, 12], 0.09, 1.8, 2.4, 0.16),
                "night": lambda: arpeggio([14, 12, 10, 9, 7, 5], 0.28, 2.0, 2.2, 0.09),
                "day": lambda: arpeggio([5, 9, 12], 0.12, 1.2, 3.0, 0.11),
                "new": lambda: noise_sweep(0.9, 14, 0.22),
                "river": lambda: noise_sweep(1.6, 45, 0.35),
                "landmark": lambda: bell(55, 1.4, 3.5, 0.45) + arpeggio([0], 0.0, 1.4, 3.0, 0.2),
            }[name]
            self.cache[name] = make()
        return name, self.cache[name]

    def too_soon(self, name, now, last):
        if name != "land":
            return False
        if now - last.get(name, -1) < 0.055:       # keep the avalanche musical, not noisy
            return True
        last[name] = now
        return False

    @staticmethod
    def to_pygame(samples):
        data = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
        channels = pygame.mixer.get_init()[2]
        if channels > 1:
            data = np.repeat(data[:, None], channels, axis=1)
        return pygame.sndarray.make_sound(np.ascontiguousarray(data))

    def play(self, events):
        if not self.live or self.muted:
            return
        now = time.perf_counter()
        for name, value in events:
            if self.too_soon(name, now, self.last):
                continue
            key, samples = self.clip(name, value)
            if key not in self.sound_cache:
                self.sound_cache[key] = self.to_pygame(samples)
            self.sound_cache[key].play()

    def toggle(self):
        self.muted = not self.muted
        if self.live:
            (pygame.mixer.pause if self.muted else pygame.mixer.unpause)()

    def soundtrack(self, timeline, seconds, path):
        """Mix the events of a recording into a WAV file."""
        total = int(RATE * seconds)
        out = np.tile(self.pad, total // len(self.pad) + 1)[:total].copy()
        last = {}
        for when, name, value in timeline:
            if not self.too_soon(name, when, last):
                mix_at(out, self.clip(name, value)[1], when)
        fade = int(RATE * 0.6)
        out[-fade:] *= np.linspace(1, 0, fade)
        out *= 0.9 / max(0.9, np.abs(out).max())   # never clip
        with wave.open(str(path), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes((out * 32767).astype(np.int16).tobytes())


