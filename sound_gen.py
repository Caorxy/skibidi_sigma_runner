import wave
import math
import struct
import random
import os

def generate_wave(filename, duration, freq_func, volume=0.5, sample_rate=44100):
    n_frames = int(duration * sample_rate)
    data = []
    for i in range(n_frames):
        t = i / sample_rate
        freq = freq_func(t, duration)
        # Sawtooth for clearer, buzzier sound
        val = 2 * (t * freq - math.floor(0.5 + t * freq))
        
        scaled = int(val * volume * 32767)
        data.append(struct.pack('<h', max(-32767, min(32767, scaled))))
    
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(b''.join(data))
    print(f"Generated {filename}")

def jump_freq(t, d):
    return 400 + (t/d) * 400

def land_freq(t, d):
    return 100 - (t/d) * 50

def collect_freq(t, d):
    if t < d * 0.1: return 1200
    if t < d * 0.2: return 1500
    return 2000

def die_freq(t, d):
    return 150 - (t/d) * 140 + random.uniform(-100, 100) # Chaos noise

def generate_chaotic_music(filename, bpm=160, length_bars=4):
    sample_rate = 44100
    quarter_note = 60 / bpm
    total_duration = length_bars * 4 * quarter_note
    data = []
    
    # Phonk-ish / Brainrot Bassline
    notes = [55, 55, 0, 55, 65, 55, 0, 73] # A1 base
    
    for i in range(int(total_duration * sample_rate)):
        t = i / sample_rate
        beat_idx = int(t / (quarter_note / 2)) % len(notes)
        freq = notes[beat_idx]
        
        # Bass kick overlay
        kick_env = 0
        if (t % quarter_note) < 0.1:
            kick_env = 1.0 - (t % quarter_note) * 10
        
        mel_val = 0
        if freq > 0:
            # Distorted Square
            val = 1 if math.sin(2 * math.pi * freq * t) > 0 else -1
            mel_val = val * 0.3
        
        # High hat noise
        hat_val = 0
        if (t % (quarter_note/2)) < 0.05:
            hat_val = random.uniform(-0.3, 0.3)

        final_val = mel_val + (kick_env * 0.5) + hat_val
        
        scaled = int(max(-1, min(1, final_val)) * 32767 * 0.5)
        data.append(struct.pack('<h', scaled))
        
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(b''.join(data))

def generate_disco_music(filename, bpm=128, length_bars=4):
    sample_rate = 44100
    quarter_note = 60 / bpm
    total_duration = length_bars * 4 * quarter_note
    data = []
    
    # Funky Bassline (Octave bouncing)
    # E2, E3, E2, E3...
    notes = [82, 164, 82, 164, 87, 174, 87, 174] 
    
    for i in range(int(total_duration * sample_rate)):
        t = i / sample_rate
        beat_t = t % quarter_note
        
        # 1. KICK DRUM (Four on the floor)
        kick = 0
        if beat_t < 0.15: # Short thud
            freq = 150 * (1 - (beat_t / 0.15))
            kick = math.sin(2 * math.pi * freq * t) * (1 - beat_t/0.15) * 0.8

        # 2. HI-HAT (Off-beat)
        hat = 0
        if (t % (quarter_note/2)) > (quarter_note/4): # The "and" of the beat
             if (t % (quarter_note/4)) < 0.05:
                 hat = random.uniform(-0.5, 0.5)
        
        # 3. BASS
        bass_idx = int(t / (quarter_note / 2)) % len(notes)
        bass_freq = notes[bass_idx]
        bass = 0
        if beat_t < 0.3: # Pluck envelope
             # FM Synthesis ish (Sine mod sine)
             mod = math.sin(2 * math.pi * bass_freq * 2 * t) * 50
             bass = math.sin(2 * math.pi * (bass_freq + mod) * t) * 0.4
             
        # Mix
        mix = kick + hat + bass
        scaled = int(max(-1, min(1, mix)) * 32767 * 0.6)
        data.append(struct.pack('<h', scaled))
        
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(b''.join(data))
    print(f"Generated {filename}")

def generate_mewing_music(filename, bpm=90, length_bars=4):
    sample_rate = 44100
    quarter_note = 60 / bpm
    total_duration = length_bars * 4 * quarter_note
    data = []
    
    # Heavenly / Sigma Choir Chords (Pad-like)
    # Just long sustained notes
    for i in range(int(total_duration * sample_rate)):
        t = i / sample_rate
        
        # Chord: A Major (A, C#, E) + Low A
        v1 = math.sin(2 * math.pi * 220 * t) # A3
        v2 = math.sin(2 * math.pi * 277.18 * t) # C#4
        v3 = math.sin(2 * math.pi * 329.63 * t) # E4
        v4 = math.sin(2 * math.pi * 110 * t) * 0.5 # A2
        
        # Slow shimmering modulation
        mod = (math.sin(t * 2) + 1) / 2
        
        mix = (v1 + v2 + v3 + v4) * 0.25 * mod
        
        scaled = int(max(-1, min(1, mix)) * 32767 * 0.7)
        data.append(struct.pack('<h', scaled))
        
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(b''.join(data))
    print(f"Generated {filename}")

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    generate_wave("assets/jump.wav", 0.1, jump_freq, 0.3)
    generate_wave("assets/land.wav", 0.05, land_freq, 0.4)
    generate_wave("assets/collect.wav", 0.2, collect_freq, 0.3)
    generate_wave("assets/die.wav", 0.5, die_freq, 0.5)
    generate_chaotic_music("assets/music.wav")
    generate_disco_music("assets/music_disco.wav")
    generate_mewing_music("assets/music_mewing.wav")
