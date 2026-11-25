import os
import wave
import struct
import math
import random

os.makedirs("manual_run/sfx", exist_ok=True)
SAMPLE_RATE = 44100

def write_wav(filename, samples):
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        data = bytearray()
        for s in samples:
            val = max(-32767, min(32767, int(s * 32767)))
            data.extend(struct.pack('<h', val))
        wav_file.writeframes(data)

# 1. Woosh Heavy
dur = 0.35
n_samples = int(dur * SAMPLE_RATE)
woosh = [((random.random() * 2 - 1) * 0.7) * math.sin((i / n_samples) * math.pi) * 0.8 for i in range(n_samples)]
write_wav("manual_run/sfx/woosh_heavy.wav", woosh)

# 2. Stamp Heavy
dur = 0.28
n_samples = int(dur * SAMPLE_RATE)
stamp = []
for i in range(n_samples):
    t = i / SAMPLE_RATE
    env = math.exp(-t * 18)
    freq = 95 * math.exp(-t * 12)
    sig = math.sin(2 * math.pi * freq * t) + (random.random() * 2 - 1) * 0.2
    stamp.append(sig * env * 0.9)
write_wav("manual_run/sfx/stamp_heavy.wav", stamp)

# 3. Marker Squeak
dur = 0.18
n_samples = int(dur * SAMPLE_RATE)
squeak = []
for i in range(n_samples):
    t = i / SAMPLE_RATE
    env = math.sin((i / n_samples) * math.pi)
    freq = 1400 + 400 * math.sin(2 * math.pi * 35 * t)
    squeak.append(math.sin(2 * math.pi * freq * t) * env * 0.6)
write_wav("manual_run/sfx/marker_squeak.wav", squeak)

# 4. Coin Drop
dur = 0.45
n_samples = int(dur * SAMPLE_RATE)
coin = []
for i in range(n_samples):
    t = i / SAMPLE_RATE
    env1 = math.exp(-t * 10)
    env2 = math.exp(-max(0, t - 0.08) * 12) if t > 0.08 else 0
    sig1 = math.sin(2 * math.pi * 2350 * t) * env1
    sig2 = math.sin(2 * math.pi * 3100 * t) * env2
    coin.append((sig1 + sig2) * 0.6)
write_wav("manual_run/sfx/coin_drop.wav", coin)

# 5. Buzz Low
dur = 0.25
n_samples = int(dur * SAMPLE_RATE)
buzz = []
for i in range(n_samples):
    t = i / SAMPLE_RATE
    env = math.exp(-t * 6)
    sig = 1.0 if math.sin(2 * math.pi * 115 * t) > 0 else -1.0
    buzz.append(sig * env * 0.45)
write_wav("manual_run/sfx/buzz_low.wav", buzz)

# 6. Paper Slide
dur = 0.24
n_samples = int(dur * SAMPLE_RATE)
slide = [((random.random() * 2 - 1) * 0.5) * (math.sin((i / n_samples) * math.pi) ** 1.5) for i in range(n_samples)]
write_wav("manual_run/sfx/paper_slide.wav", slide)

# 7. Paper Rip
dur = 0.22
n_samples = int(dur * SAMPLE_RATE)
rip = [((random.random() * 2 - 1) * 0.9) * math.exp(-(i / n_samples) * 7) * math.sin((i / n_samples) * math.pi) for i in range(n_samples)]
write_wav("manual_run/sfx/paper_rip.wav", rip)

print("Generated 7 WAV files in manual_run/sfx/")
