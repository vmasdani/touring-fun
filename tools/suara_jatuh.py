"""Dev-only: builds jalan-desa/assets/sound/jatuh.wav, the sound of a fall, from two recordings of Freesound (both CC0, see jalan-desa/CREDITS.md).

    python tools/suara_jatuh.py --port 8101 [--lembar out.png]

Needs the development server and the two previews in downloads/suara/jatuh/ (git-ignored):
    395040_7487276.mp3  https://cdn.freesound.org/previews/395/395040_7487276-hq.mp3  "Scooter_Fall_Over_Impact_Fiberglass_Asphalt.wav" by AslakHostaker
    164676_2104797.mp3  https://cdn.freesound.org/previews/164/164676_2104797-hq.mp3  "Metal pipe along concrete 3.wav"
There is no ffmpeg here: the headless browser decodes them. The file holds two pieces one after the other, mono, 24 kHz, 16 bit:
    0 to HANTAM s       the scooter hitting the asphalt (the first of the two falls of the recording)
    HANTAM s to the end  metal dragged over concrete, with everything below 900 Hz taken out (the pipe rings there; a bike does not)
sound.js (`JATUH`) must hold the same two lengths.
"""
import argparse, os, sys, tempfile, wave
import numpy as np
from playwright.sync_api import sync_playwright
from shot import BRAVE, TMP

SR, HANTAM, SERET = 24000, 1.3, 1.15  # seconds of each piece
SUMBER = 'downloads/suara/jatuh'; KE = 'jalan-desa/assets/sound/jatuh.wav'
JS = '''async (n) => { const a = await (await fetch('/%s/' + n + '.mp3')).arrayBuffer(); const c = new OfflineAudioContext(1, 1, %d); const b = await c.decodeAudioData(a); const m = new Float32Array(b.length); for (let k = 0; k < b.numberOfChannels; k++) { const d = b.getChannelData(k); for (let i = 0; i < m.length; i++) m[i] += d[i] / b.numberOfChannels; } return Array.from(m).map((x) => Math.round(x * 32767)); }''' % (SUMBER, SR)


def tepi(a, masuk, keluar):  # fades at both ends, in seconds
    a = a.copy(); i, o = int(masuk * SR), int(keluar * SR); a[:i] *= np.linspace(0, 1, i) ** 2; a[-o:] *= np.linspace(1, 0, o) ** 2; return a


def lolos_atas(a, f):  # takes out what lies below f Hz, with a soft edge of a third of an octave
    A = np.fft.rfft(a); q = np.fft.rfftfreq(len(a), 1 / SR); A *= np.clip((np.log2(np.maximum(q, 1) / f) + 0.33) / 0.33, 0, 1); return np.fft.irfft(A, len(a))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--port', type=int, default=8101); ap.add_argument('--lembar'); a = ap.parse_args(); R = {}
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True, args=['--mute-audio', '--disable-brave-update', '--no-first-run'])
        page = ctx.pages[0] if ctx.pages else ctx.new_page(); page.goto(f'http://localhost:{a.port}/tools/lihat_sf.html?uid=0', wait_until='domcontentloaded')
        for n in ('395040_7487276', '164676_2104797'): R[n] = np.array(page.evaluate(JS, n), dtype=np.float64) / 32767
        ctx.close()
    j = R['395040_7487276']; mulai = int(np.argmax(np.abs(j) > 0.03)) - int(0.012 * SR)  # 12 ms before the first of the two falls
    hantam = tepi(j[mulai: mulai + int(HANTAM * SR)], 0.004, 0.25); hantam *= 0.9 / np.abs(hantam).max()
    s = R['164676_2104797']; seret = tepi(lolos_atas(s[int(1.42 * SR): int((1.42 + SERET) * SR)], 900), 0.03, 0.3); seret *= 0.6 / np.abs(seret).max()  # after the knock at 1.3 s of that recording
    semua = np.concatenate([hantam, seret]); w = wave.open(KE, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(semua, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
    print(KE, '%.3f s' % (len(semua) / SR), os.path.getsize(KE), 'bytes; pieces', len(hantam) / SR, len(seret) / SR, 'rms %.3f %.3f' % (np.sqrt((hantam ** 2).mean()), np.sqrt((seret ** 2).mean())))
    if a.lembar: np.save(a.lembar + '.npy', semua.astype(np.float32))


if __name__ == '__main__': sys.exit(main())
