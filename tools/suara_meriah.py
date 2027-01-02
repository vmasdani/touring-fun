"""Dev-only: builds jalan-desa/assets/sound/meriah.wav, the short sounds of the career mode's effects (meriah.js), from ten recordings (all CC0, see jalan-desa/CREDITS.md).

    python tools/suara_meriah.py --dari downloads/suara/meriah

The folder (git-ignored) holds the sources under these names:
    878619_19512113.mp3, 495643_1380624.mp3, 470710_9906084.mp3, 879808_19512113.mp3, 878598_19512113.mp3   Freesound previews: https://cdn.freesound.org/previews/878/878619_19512113-hq.mp3 and so on
    bookClose.ogg, bookPlace3.ogg     from https://opengameart.org/sites/default/files/RPGsounds_Kenney.zip
    pluck_001.ogg                     from https://opengameart.org/sites/default/files/kenney_interfaceSounds.zip
    jingles_STEEL10.ogg, jingles_PIZZA05.ogg   from https://opengameart.org/sites/default/files/jingleSounds_Kenney.zip
There is no ffmpeg here: the headless browser decodes them. The file holds the pieces one after the other, mono, 24 kHz, 16 bit, each with its peak at 0.9 and 10 ms of silence after it.
It prints the lines for REKAM in meriah.js, which must hold the same starts and lengths; the third number there, the loudness, is kept by hand.
"""
import argparse, base64, os, sys, tempfile, wave
import numpy as np
from playwright.sync_api import sync_playwright
from shot import BRAVE, TMP

SR = 24000; KE = 'jalan-desa/assets/sound/meriah.wav'
JS = '''async (s) => { const r = Uint8Array.from(atob(s), (c) => c.charCodeAt(0)), b = await new OfflineAudioContext(1, 1, %d).decodeAudioData(r.buffer), m = new Float32Array(b.length); for (let k = 0; k < b.numberOfChannels; k++) { const d = b.getChannelData(k); for (let i = 0; i < m.length; i++) m[i] += d[i] / b.numberOfChannels; } return Array.from(m).map((x) => Math.round(x * 32767)); }''' % SR
# name: [file, from s, length s, fade in s, fade out s, keep only Hz from, to]
POTONG = {
    'kas': ['878619_19512113.mp3', 0, 0.7, 0.001, 0.25, 120, 0], 'koin': ['495643_1380624.mp3', 0, 0.22, 0.001, 0.1, 300, 0], 'tuk': ['bookClose.ogg', 0.045, 0.18, 0.003, 0.07, 0, 1600], 'cap': ['470710_9906084.mp3', 0.49, 0.36, 0.003, 0.14, 0, 0],
    'naik': ['pluck_001.ogg', 0, 0.1, 0.001, 0.04, 100, 0], 'ding': ['879808_19512113.mp3', 0, 0.65, 0.001, 0.35, 200, 0], 'motor': ['jingles_STEEL10.ogg', 0, 0.8, 0.001, 0.25, 0, 0], 'gelar': ['878598_19512113.mp3', 0.4, 1.0, 0.03, 0.45, 150, 0], 'putus': ['jingles_PIZZA05.ogg', 0, 0.42, 0.001, 0.14, 0, 0],
}


def saring(a, dari, ke):  # keeps what lies between two frequencies, with soft edges of half an octave
    if not dari and not ke: return a
    A = np.fft.rfft(a, 2 * len(a)); q = np.maximum(np.fft.rfftfreq(2 * len(a), 1 / SR), 1)
    if dari: A *= np.clip(1 + 2 * np.log2(q / dari), 0, 1)
    if ke: A *= np.clip(1 - 2 * np.log2(q / ke), 0, 1)
    return np.fft.irfft(A)[:len(a)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dari', default='downloads/suara/meriah'); a = ap.parse_args(); R = {}
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True, args=['--mute-audio', '--disable-brave-update', '--no-first-run']); page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for n in {p[0] for p in POTONG.values()} | {'bookPlace3.ogg'}: R[n] = np.array(page.evaluate(JS, base64.b64encode(open(os.path.join(a.dari, n), 'rb').read()).decode()), dtype=np.float64) / 32767
        ctx.close()
    L, at = [], 0
    for n, (f, t0, lama, masuk, keluar, lo, hi) in POTONG.items():
        i = int(t0 * SR); s = R[f][i: i + int(lama * SR)].copy()
        if n == 'cap':  # a stamp on a desk is all bass: the knock of a book laid down gives it an edge that a phone can play
            b = R['bookPlace3.ogg']; b = b[max(0, int(np.argmax(np.abs(b) > 0.3)) - 40):]; k = int(np.argmax(np.abs(s) > 0.3)); m = min(len(b), len(s) - k); s[k: k + m] += 0.55 * b[:m]
        s = saring(s, lo, hi); u, v = int(masuk * SR), int(keluar * SR); s[:u] *= np.linspace(0, 1, u); s[-v:] *= np.linspace(1, 0, v) ** 2; s *= 0.9 / np.abs(s).max()
        print("  %s: [%.3f, %.3f, ]," % (n, at / SR, len(s) / SR), 'rms %.3f' % np.sqrt((s ** 2).mean())); L += [s, np.zeros(SR // 100)]; at += len(s) + SR // 100
    semua = np.concatenate(L); w = wave.open(KE, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(semua, -1, 1) * 32767).astype('<i2').tobytes()); w.close(); print(KE, '%.2f s' % (len(semua) / SR), os.path.getsize(KE), 'bytes')


if __name__ == '__main__': sys.exit(main())
