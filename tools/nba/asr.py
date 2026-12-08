import sys, json, time
import numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
for n in sys.argv[1:]:
    t0 = time.time()
    sr, x = wavfile.read(f"aud/{n}.wav"); x = (x.astype(np.float32) / 32768.0)
    segs, info = m.transcribe(x, word_timestamps=False, vad_filter=True, beam_size=1)
    out = [{"s": round(s.start, 2), "e": round(s.end, 2), "t": s.text.strip()} for s in segs]
    json.dump({"lang": info.language, "segs": out}, open(f"aud/{n}.json", "w"), ensure_ascii=False, indent=0)
    print(n, info.language, len(out), "segments", round(time.time() - t0), "s", flush=True)
