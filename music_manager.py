"""
music_manager.py
─────────────────────────────────────────────────────────────────
Procedurally generates looping background music that sounds like
a cheerful mobile word/puzzle game (think Wordscapes, Word Connect).

Architecture:
  • Three layered tracks generated with numpy + pygame.sndarray
      - MENU   : bright, bouncy xylophone-style melody
      - GAME   : focused, gentle background beat with melodic loop
      - WINNER : upbeat fanfare loop
  • All generated at startup — no audio files needed
  • Volume fades smoothly between tracks (cross-fade)
  • Press M to mute/unmute (shared with SoundManager)
"""

import numpy as np
import pygame
import threading
import time

SAMPLE_RATE = 44100
CHANNELS    = 2   # stereo

# ── Music note frequencies (equal temperament, A4 = 440 Hz) ──
def note(name):
    """Convert note name like 'C5' or 'G#4' to Hz."""
    NOTES = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4,
             'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9,
             'A#': 10, 'B': 11}
    if len(name) == 2:
        n, octave = name[0], int(name[1])
        semitone  = NOTES[n]
    else:
        n, octave = name[:2], int(name[2])
        semitone  = NOTES[n]
    midi = (octave + 1) * 12 + semitone
    return 440.0 * (2 ** ((midi - 69) / 12))


# ── Waveform generators ───────────────────────────────────────
def _sine(freq, dur, vol=0.5, fade_out=True):
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    w = np.sin(2 * np.pi * freq * t) * vol
    if fade_out:
        env = np.linspace(1.0, 0.0, n)
        w  *= env
    return w

def _square_soft(freq, dur, vol=0.3):
    """Soft square wave (xylophone-like)."""
    n  = int(SAMPLE_RATE * dur)
    t  = np.linspace(0, dur, n, endpoint=False)
    # sum of odd harmonics with decreasing amplitude
    w  = np.sin(2 * np.pi * freq * t)
    w += np.sin(2 * np.pi * freq * 3 * t) * 0.3
    w += np.sin(2 * np.pi * freq * 5 * t) * 0.1
    env = np.exp(-t * 8)   # quick decay — marimba-like
    return w * env * vol

def _pluck(freq, dur, vol=0.45):
    """Karplus-Strong style plucked string."""
    delay  = max(1, int(SAMPLE_RATE / freq))
    n      = int(SAMPLE_RATE * dur)
    buf    = np.random.uniform(-1, 1, delay).astype(np.float64)
    out    = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % delay]
        buf[i % delay] = 0.498 * (buf[i % delay] + buf[(i + 1) % delay])
    env    = np.linspace(1.0, 0.0, n) ** 0.3
    return out * env * vol

def _bell(freq, dur, vol=0.4):
    """Bell/glockenspiel tone."""
    n = int(SAMPLE_RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    w  = np.sin(2 * np.pi * freq       * t) * 0.6
    w += np.sin(2 * np.pi * freq * 2.0 * t) * 0.25
    w += np.sin(2 * np.pi * freq * 3.0 * t) * 0.10
    w += np.sin(2 * np.pi * freq * 4.1 * t) * 0.05   # slight inharmonicity
    env = np.exp(-t * 3.5)
    return w * env * vol

def _pad(freq, dur, vol=0.18):
    """Soft pad chord tone (slow attack, slow release)."""
    n   = int(SAMPLE_RATE * dur)
    t   = np.linspace(0, dur, n, endpoint=False)
    w   = (np.sin(2 * np.pi * freq       * t)
         + np.sin(2 * np.pi * freq * 1.5 * t) * 0.5
         + np.sin(2 * np.pi * freq * 2.0 * t) * 0.2)
    atk = min(n, int(SAMPLE_RATE * 0.15))
    rel = min(n, int(SAMPLE_RATE * 0.25))
    env = np.ones(n)
    env[:atk]  = np.linspace(0, 1, atk)
    env[-rel:] = np.linspace(1, 0, rel)
    return w * env * vol

def _kick(dur=0.18, vol=0.55):
    """Punchy kick drum."""
    n   = int(SAMPLE_RATE * dur)
    t   = np.linspace(0, dur, n, endpoint=False)
    freq_sweep = np.linspace(180, 40, n)
    phase      = np.cumsum(2 * np.pi * freq_sweep / SAMPLE_RATE)
    w          = np.sin(phase) * np.exp(-t * 22) * vol
    return w

def _hihat(dur=0.04, vol=0.20):
    """Closed hi-hat."""
    n   = int(SAMPLE_RATE * dur)
    w   = np.random.uniform(-1, 1, n)
    env = np.exp(-np.linspace(0, 1, n) * 25)
    return w * env * vol

def _snare(dur=0.12, vol=0.35):
    """Snare."""
    n   = int(SAMPLE_RATE * dur)
    t   = np.linspace(0, dur, n, endpoint=False)
    w   = np.sin(2 * np.pi * 200 * t) * np.exp(-t * 30)
    w  += np.random.uniform(-0.5, 0.5, n) * np.exp(-t * 15)
    return w * vol


# ── Mix helper ────────────────────────────────────────────────
def _mix_into(buf, wave, t_start):
    s = int(t_start * SAMPLE_RATE)
    e = s + len(wave)
    if e > len(buf):
        wave = wave[:len(buf) - s]
        e    = len(buf)
    buf[s:e] += wave


def _to_stereo_sound(mono, master_vol=0.55):
    mono   = np.clip(mono * master_vol, -1, 1)
    data   = (mono * 32767).astype(np.int16)
    stereo = np.ascontiguousarray(np.column_stack([data, data]))
    return pygame.sndarray.make_sound(stereo)


# ════════════════════════════════════════════════════════════════
#  TRACK BUILDERS
# ════════════════════════════════════════════════════════════════

def _build_menu_track():
    """
    Bright, bouncy xylophone melody — Wordscapes / Word Connect style.
    C major pentatonic, 120 BPM, 8-bar loop (~16 seconds).
    """
    bpm    = 120
    beat   = 60.0 / bpm          # 0.5 s
    bar    = beat * 4            # 2.0 s
    bars   = 8
    total  = bar * bars          # 16 s
    buf    = np.zeros(int(SAMPLE_RATE * total))

    # ── Main melody (glockenspiel / bell) ─────────────────────
    # C major pentatonic: C D E G A
    melody = [
        # bar 1
        ('C5', 0.0,  beat*0.5), ('E5', beat*0.5, beat*0.5),
        ('G5', beat,  beat*0.5), ('A5', beat*1.5, beat*0.5),
        # bar 2
        ('G5', bar,   beat*0.75), ('E5', bar+beat*0.75, beat*0.25),
        ('D5', bar+beat, beat),
        # bar 3
        ('C5', bar*2,  beat*0.5), ('D5', bar*2+beat*0.5, beat*0.5),
        ('E5', bar*2+beat, beat*0.5), ('G5', bar*2+beat*1.5, beat*0.5),
        # bar 4
        ('A5', bar*3,  beat*1.5), ('G5', bar*3+beat*1.5, beat*0.5),
        # bar 5
        ('E5', bar*4,  beat*0.5), ('G5', bar*4+beat*0.5, beat*0.5),
        ('A5', bar*4+beat, beat*0.5), ('C6', bar*4+beat*1.5, beat*0.5),
        # bar 6
        ('A5', bar*5,  beat*0.75), ('G5', bar*5+beat*0.75, beat*0.25),
        ('E5', bar*5+beat, beat),
        # bar 7
        ('D5', bar*6,  beat*0.5), ('E5', bar*6+beat*0.5, beat*0.5),
        ('G5', bar*6+beat, beat*0.5), ('A5', bar*6+beat*1.5, beat*0.5),
        # bar 8  (resolve)
        ('C5', bar*7,  beat*2),
    ]

    for n_name, t_start, dur in melody:
        w = _bell(note(n_name), min(dur, beat), vol=0.55)
        _mix_into(buf, w, t_start)

    # ── Counter melody (plucked, lower octave) ─────────────────
    counter = [
        ('C4', 0.0,   beat),     ('G4', beat,   beat),
        ('C4', bar,   beat),     ('A4', beat+bar, beat),
        ('F4', bar*2, beat),     ('G4', beat+bar*2, beat),
        ('C4', bar*3, beat*2),
        ('F4', bar*4, beat),     ('G4', beat+bar*4, beat),
        ('E4', bar*5, beat),     ('A4', beat+bar*5, beat),
        ('F4', bar*6, beat),     ('G4', beat+bar*6, beat),
        ('C4', bar*7, beat*2),
    ]
    for n_name, t_start, dur in counter:
        w = _pluck(note(n_name), min(dur+0.1, beat*1.5), vol=0.28)
        _mix_into(buf, w, t_start)

    # ── Pad chords (every 2 bars) ──────────────────────────────
    chords = [
        # (root, third, fifth)
        (0.0,    'C4', 'E4', 'G4'),
        (bar*2,  'F4', 'A4', 'C5'),
        (bar*4,  'G4', 'B4', 'D5'),
        (bar*6,  'C4', 'E4', 'G4'),
    ]
    for t_start, r, th, fh in chords:
        for n_name in (r, th, fh):
            w = _pad(note(n_name), bar*2 - 0.05, vol=0.14)
            _mix_into(buf, w, t_start)

    # ── Light rhythm ───────────────────────────────────────────
    for b in range(int(total / beat)):
        t = b * beat
        if b % 4 == 0:
            _mix_into(buf, _kick(vol=0.35),   t)
        if b % 4 == 2:
            _mix_into(buf, _snare(vol=0.22),  t)
        _mix_into(buf, _hihat(vol=0.12), t)
        if b % 2 == 1:
            _mix_into(buf, _hihat(dur=0.03, vol=0.07), t + beat*0.5)

    return _to_stereo_sound(buf, master_vol=0.52)


def _build_game_track():
    """
    Calm, focused background loop — gentle beat + soft melody.
    Slightly slower (100 BPM), 8 bars (~19.2 s).
    Inspired by Wordscapes in-game ambient music.
    """
    bpm    = 100
    beat   = 60.0 / bpm
    bar    = beat * 4
    bars   = 8
    total  = bar * bars
    buf    = np.zeros(int(SAMPLE_RATE * total))

    # ── Soft melody (bell, quieter) ────────────────────────────
    melody = [
        ('E5', 0.0,   beat*0.6), ('G5', beat*0.75, beat*0.6),
        ('A5', beat*1.5, beat*0.8),
        ('G5', bar,   beat*0.6), ('E5', bar+beat*0.75, beat),
        ('D5', bar*2, beat*0.8), ('E5', bar*2+beat, beat*0.6),
        ('G5', bar*2+beat*1.5, beat*0.6),
        ('A5', bar*3, beat*1.2), ('G5', bar*3+beat*1.5, beat*0.5),
        ('E5', bar*4, beat*0.6), ('D5', bar*4+beat*0.75, beat*0.6),
        ('C5', bar*4+beat*1.5, beat*0.8),
        ('D5', bar*5, beat*0.6), ('E5', bar*5+beat*0.75, beat),
        ('G5', bar*6, beat*0.6), ('A5', bar*6+beat*0.75, beat*0.6),
        ('G5', bar*6+beat*1.5, beat*0.6),
        ('E5', bar*7, beat*2),
    ]
    for n_name, t_start, dur in melody:
        w = _bell(note(n_name), dur, vol=0.38)
        _mix_into(buf, w, t_start)

    # ── Bass line (plucked, every bar) ─────────────────────────
    bass = [
        ('C3', 0.0),   ('C3', bar),   ('F3', bar*2),  ('G3', bar*3),
        ('A3', bar*4), ('F3', bar*5), ('G3', bar*6),   ('C3', bar*7),
    ]
    for n_name, t_start in bass:
        w = _pluck(note(n_name), beat*1.8, vol=0.32)
        _mix_into(buf, w, t_start)
        # add fifth
        fifth_map = {'C3':'G3','F3':'C4','G3':'D4','A3':'E4'}
        if n_name in fifth_map:
            w2 = _pluck(note(fifth_map[n_name]), beat*1.4, vol=0.16)
            _mix_into(buf, w2, t_start + beat*0.5)

    # ── Pad (whole bars) ──────────────────────────────────────
    pad_chords = [
        (0.0,   'C4', 'E4', 'G4'),
        (bar*2, 'F4', 'A4', 'C5'),
        (bar*4, 'A4', 'C5', 'E5'),
        (bar*6, 'G4', 'B4', 'D5'),
    ]
    for t_start, r, th, fh in pad_chords:
        for n_name in (r, th, fh):
            w = _pad(note(n_name), bar*2 - 0.05, vol=0.10)
            _mix_into(buf, w, t_start)

    # ── Gentle rhythm ──────────────────────────────────────────
    for b in range(int(total / beat)):
        t = b * beat
        if b % 4 == 0:
            _mix_into(buf, _kick(vol=0.28),  t)
        if b % 4 == 2:
            _mix_into(buf, _snare(vol=0.16), t)
        _mix_into(buf, _hihat(dur=0.03, vol=0.09), t)

    return _to_stereo_sound(buf, master_vol=0.45)


def _build_winner_track():
    """
    Short upbeat fanfare loop — celebratory, major key.
    """
    bpm   = 140
    beat  = 60.0 / bpm
    bar   = beat * 4
    bars  = 4
    total = bar * bars
    buf   = np.zeros(int(SAMPLE_RATE * total))

    # Fanfare melody
    fanfare = [
        ('C5', 0.0,        beat*0.4),
        ('E5', beat*0.4,   beat*0.4),
        ('G5', beat*0.8,   beat*0.4),
        ('C6', beat*1.2,   beat*0.8),
        ('B5', beat*2.0,   beat*0.4),
        ('A5', beat*2.4,   beat*0.4),
        ('G5', beat*2.8,   beat*1.2),
        ('E5', bar+0.0,    beat*0.4),
        ('G5', bar+beat*0.4, beat*0.4),
        ('A5', bar+beat*0.8, beat*0.4),
        ('C6', bar+beat*1.2, beat*1.6),
        ('G5', bar*2,      beat*0.4),
        ('A5', bar*2+beat*0.4, beat*0.4),
        ('B5', bar*2+beat*0.8, beat*0.4),
        ('C6', bar*2+beat*1.2, beat*0.4),
        ('D6', bar*2+beat*1.6, beat*0.4),
        ('E6', bar*2+beat*2.0, beat*2.0),
        ('C6', bar*3,      beat*0.5),
        ('G5', bar*3+beat*0.5, beat*0.5),
        ('E5', bar*3+beat*1.0, beat*0.5),
        ('C5', bar*3+beat*1.5, beat*2.5),
    ]
    for n_name, t_start, dur in fanfare:
        w = _bell(note(n_name), dur, vol=0.6)
        _mix_into(buf, w, t_start)
        # add harmony a third below
        third_down = {
            'C6':'A5','B5':'G5','A5':'F5','G5':'E5','E5':'C5',
            'D6':'B5','E6':'C6','C5':'A4',
        }
        if n_name in third_down:
            w2 = _bell(note(third_down[n_name]), dur, vol=0.25)
            _mix_into(buf, w2, t_start)

    # Rhythm — energetic
    for b in range(int(total / beat)):
        t = b * beat
        _mix_into(buf, _kick(vol=0.45),  t)
        if b % 2 == 1:
            _mix_into(buf, _snare(vol=0.30), t)
        _mix_into(buf, _hihat(dur=0.03, vol=0.15), t)
        _mix_into(buf, _hihat(dur=0.025, vol=0.10), t + beat*0.5)

    return _to_stereo_sound(buf, master_vol=0.60)


# ════════════════════════════════════════════════════════════════
#  MUSIC MANAGER
# ════════════════════════════════════════════════════════════════

class MusicManager:
    """
    Manages background music tracks with smooth cross-fading.

    Usage:
        mm = get_music_manager()
        mm.play('menu')    # start menu music
        mm.play('game')    # cross-fade to game music
        mm.play('winner')  # switch to winner fanfare
        mm.stop()
        mm.toggle()        # mute / unmute
    """

    TRACKS = ('menu', 'game', 'winner')
    FADE_STEPS  = 30      # frames to cross-fade
    BASE_VOL    = 0.65    # master volume

    def __init__(self):
        self.enabled      = True
        self._sounds      = {}
        self._channels    = {}   # track_name → pygame.Channel
        self._current     = None
        self._target      = None
        self._fade_in_ch  = None
        self._fade_out_ch = None
        self._fade_step   = 0
        self._built       = False

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16,
                                  channels=CHANNELS, buffer=1024)
            # Reserve 8 channels: 0-2 for music, 3-7 for SFX
            pygame.mixer.set_num_channels(8)
            self._music_channels = [pygame.mixer.Channel(i) for i in range(3)]
            self._ch_idx         = {t: i for i, t in enumerate(self.TRACKS)}

            # Build in background thread so startup is instant
            t = threading.Thread(target=self._build_all, daemon=True)
            t.start()
        except Exception as e:
            print(f"[Music] Disabled: {e}")
            self.enabled = False

    def _build_all(self):
        try:
            self._sounds['menu']   = _build_menu_track()
            self._sounds['game']   = _build_game_track()
            self._sounds['winner'] = _build_winner_track()
            self._built = True
            print("[Music] All tracks ready.")
            # If a track was requested before build completed, play it now
            if self._target and self._current != self._target:
                self._start_track(self._target)
        except Exception as e:
            print(f"[Music] Build failed: {e}")
            self.enabled = False

    def _ch(self, track):
        return self._music_channels[self._ch_idx[track]]

    def _start_track(self, track):
        if track not in self._sounds:
            return
        ch = self._ch(track)
        ch.set_volume(self.BASE_VOL if self.enabled else 0.0)
        ch.play(self._sounds[track], loops=-1, fade_ms=600)
        self._current = track

    def play(self, track):
        """Switch to named track with cross-fade."""
        if not self.enabled or track not in self.TRACKS:
            return
        if track == self._current:
            return
        self._target = track
        if not self._built:
            return   # will auto-play once built
        if self._current:
            # fade out old
            old_ch = self._ch(self._current)
            old_ch.fadeout(500)
        self._start_track(track)

    def stop(self):
        for ch in self._music_channels:
            ch.fadeout(400)
        self._current = None

    def toggle(self):
        """Mute / unmute music."""
        self.enabled = not self.enabled
        vol = self.BASE_VOL if self.enabled else 0.0
        for ch in self._music_channels:
            ch.set_volume(vol)
        return self.enabled

    def set_volume(self, vol):
        """Set master music volume (0.0–1.0)."""
        self.BASE_VOL = max(0.0, min(1.0, vol))
        if self.enabled and self._current:
            self._ch(self._current).set_volume(self.BASE_VOL)

    def is_enabled(self):
        return self.enabled


# ── Singleton ─────────────────────────────────────────────────
_instance = None

def get_music_manager():
    global _instance
    if _instance is None:
        _instance = MusicManager()
    return _instance


# ════════════════════════════════════════════════════════════════
#  SOUND MANAGER — semua SFX (tut, click, correct, dll)
#  Digabungkan dalam music_manager.py supaya satu file sahaja
# ════════════════════════════════════════════════════════════════
class SoundManager:
    def __init__(self):
        self.enabled = True
        self._sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            self._build_all()
        except Exception as e:
            print(f"[Sound] Disabled: {e}")
            self.enabled = False

    def _to_sound(self, mono):
        mono   = np.clip(mono, -32767, 32767).astype(np.int16)
        stereo = np.ascontiguousarray(np.column_stack([mono, mono]))
        return pygame.sndarray.make_sound(stereo)

    def _sine(self, freq, dur, vol=0.5):
        t = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
        return np.sin(2 * np.pi * freq * t) * np.linspace(1.0, 0.0, len(t)) * vol

    def _sweep(self, f1, f2, dur, vol=0.5):
        freq  = np.linspace(f1, f2, int(SAMPLE_RATE * dur))
        phase = np.cumsum(2 * np.pi * freq / SAMPLE_RATE)
        return np.sin(phase) * np.linspace(vol, 0.0, len(phase))

    def _mix(self, layers, total_dur):
        buf = np.zeros(int(SAMPLE_RATE * total_dur))
        for wave, t_start in layers:
            s = int(t_start * SAMPLE_RATE)
            e = s + len(wave)
            if e > len(buf): e = len(buf)
            buf[s:e] += wave[:e - s]
        return buf

    def _tut(self, freq, dur=0.07, vol=0.7):
        t   = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
        w   = np.sin(2 * np.pi * freq * t) * 0.7
        w  += np.sin(2 * np.pi * freq * 2 * t) * 0.2
        w  += np.sin(2 * np.pi * freq * 3 * t) * 0.08
        atk = int(SAMPLE_RATE * 0.004)
        env = np.ones(len(t))
        env[:atk] = np.linspace(0, 1, atk)
        env[atk:] = np.linspace(1, 0, len(t) - atk) ** 1.5
        return w * env * vol

    def _build_all(self):
        sr = SAMPLE_RATE

        w = self._tut(freq=880, dur=0.08, vol=0.75)
        self._sounds['tile_click'] = self._to_sound((w * 32767).astype(np.int16))

        w = self._tut(freq=600, dur=0.06, vol=0.65)
        self._sounds['tile_return'] = self._to_sound((w * 32767).astype(np.int16))

        w = self._tut(freq=700, dur=0.09, vol=0.72)
        self._sounds['btn_click'] = self._to_sound((w * 32767).astype(np.int16))

        w = self._sweep(300, 760, 0.18, 0.6)
        self._sounds['submit'] = self._to_sound((w * 32767).astype(np.int16))

        layers = [
            (self._sine(523, 0.22, 0.50), 0.00),
            (self._sine(659, 0.22, 0.50), 0.15),
            (self._sine(784, 0.22, 0.50), 0.30),
            (self._sine(1047, 0.35, 0.55), 0.45),
        ]
        self._sounds['correct'] = self._to_sound((self._mix(layers, 0.82) * 32767).astype(np.int16))

        w  = self._sweep(420, 160, 0.38, 0.7)
        w += np.random.uniform(-0.08, 0.08, len(w))
        self._sounds['wrong'] = self._to_sound((w * 32767).astype(np.int16))

        layers = [(self._sine(440, 0.15, 0.45), 0.00), (self._sine(554, 0.15, 0.45), 0.16)]
        self._sounds['hint'] = self._to_sound((self._mix(layers, 0.34) * 32767).astype(np.int16))

        pitches = [680, 720, 760, 800, 840]
        layers  = [(self._tut(p, dur=0.055, vol=0.45), i * 0.068) for i, p in enumerate(pitches)]
        self._sounds['shuffle'] = self._to_sound((self._mix(layers, 0.42) * 32767).astype(np.int16))

        w = self._sweep(820, 260, 0.22, 0.5)
        self._sounds['skip'] = self._to_sound((w * 32767).astype(np.int16))

        w = self._tut(freq=1100, dur=0.06, vol=0.70)
        self._sounds['tick'] = self._to_sound((w * 32767).astype(np.int16))

        notes  = [(600, 0.14), (480, 0.14), (380, 0.14), (260, 0.26)]
        layers = []
        t_pos  = 0.0
        for freq, dur in notes:
            layers.append((self._sine(freq, dur, 0.65), t_pos))
            t_pos += dur
        self._sounds['timesup'] = self._to_sound((self._mix(layers, t_pos + 0.05) * 32767).astype(np.int16))

        notes = [(523,0.00,0.14),(659,0.12,0.14),(784,0.24,0.14),
                 (523,0.36,0.10),(784,0.44,0.10),(1047,0.52,0.45)]
        layers = []
        for freq, t_start, dur in notes:
            t    = np.linspace(0, dur, int(sr * dur))
            wave = (np.sin(2*np.pi*freq*t)*0.55
                  + np.sin(2*np.pi*freq*2*t)*0.20
                  + np.sin(2*np.pi*freq*3*t)*0.08)
            wave *= np.linspace(1.0, 0.0, len(t))
            layers.append((wave, t_start))
        self._sounds['winner'] = self._to_sound((self._mix(layers, 1.02) * 32767).astype(np.int16))

        w = self._tut(freq=520, dur=0.08, vol=0.68)
        self._sounds['back_btn'] = self._to_sound((w * 32767).astype(np.int16))

        w = self._tut(freq=660, dur=0.09, vol=0.70)
        self._sounds['menu_btn'] = self._to_sound((w * 32767).astype(np.int16))

    def play(self, name):
        if not self.enabled: return
        s = self._sounds.get(name)
        if s:
            try: s.play()
            except: pass

    def toggle(self):
        self.enabled = not self.enabled
        return self.enabled

    def is_enabled(self):
        return self.enabled


# ── Sound Singleton ────────────────────────────────────────────
_sfx_instance = None

def get_sound_manager():
    global _sfx_instance
    if _sfx_instance is None:
        _sfx_instance = SoundManager()
    return _sfx_instance