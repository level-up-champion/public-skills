#!/usr/bin/env python3
"""Local transcription of audio/video with mlx-whisper (Apple Silicon). Audio never leaves the Mac.

Usage:  transcribe FILE [FILE ...] [--single | --fast] [--lang de] [--out-lang en|cs] [--prompt "terms, names"]
        transcribe FILE --inputs [1-3,4-6,…]     inputs for fixing the transcript in parts
        transcribe FILE --join                   fixed parts → '<name> – transcript.md'

The recording is cut in pauses into parts of ~10 min. Each part is transcribed on its own and
saved as soon as it is done, so a crashed run continues from the first unfinished part. Silence
longer than 20 s is not sent to the model. The default makes two transcripts with different
models (main + second opinion) and a list of the places where they differ. When the Mac gets
hot or runs out of memory, the run slows down by itself.

--lang is the language spoken in the recording. --out-lang is the language of the file names,
headings and messages (default: DEFAULT_LANG below). Output goes to a work folder next to the
source, for example with --out-lang en:
  'transcribe-work/<name> – raw.md'             main transcript + section "To check"
  'transcribe-work/<name> – second opinion.md'  transcript by the second model
  'transcribe-work/<name> – differences.md'     where the transcripts differ (input for fixing)
  'transcribe-work/fix/input-A-B.md'            with --inputs: all an agent needs to fix parts A–B
"""
import argparse, ctypes, ctypes.util, datetime, difflib, glob, json, os, re, statistics
import subprocess, sys, time
from pathlib import Path

# Default language of the recording and of the output (any Whisper language code).
DEFAULT_LANG = "en"

LARGE = "mlx-community/whisper-large-v3-mlx"
TURBO = "mlx-community/whisper-large-v3-turbo"

# Model settings. Why these: see "Tested settings" in SKILL.md.
PRIMARY = dict(name="large-v3", path_or_hf_repo=LARGE, condition_on_previous_text=False)
SECOND = dict(name="large-v3-turbo", path_or_hf_repo=TURBO, condition_on_previous_text=False)
FAST = SECOND

# Cutting into parts: a crash loses at most one part, and long silence is not sent to the model.
CHUNK = 600.0         # target length of a part (s)
SEARCH = 60.0         # how far from the target to look for a pause to cut in
SKIP = 20.0           # continuous silence at least this long is not sent to the model
PAD = 1.0             # silence kept around speech, so no start or fade-out is cut off
PLAN_VERSION = 1      # bump when the cutting changes, so parts cut the old way are not taken from cache

# Sentences Whisper invents in silence (it learned them from subtitles in its training data).
# Nobody says subtitle credits aloud, so those always go.
HALLUCINATIONS = re.compile(
    r"titulky vytvořil|titulky vytvořila|titulky:|subtitles by|amara\.org|www\.\S+\.cz$", re.I)
# Speakers often really say the end-of-video phrases, so throwing them out everywhere loses real speech.
# They go only in silence; where the audio has speech they stay and are listed for checking.
OUTROS = re.compile(r"thank you for watching|thanks for watching|please subscribe|like and subscribe", re.I)
OUTRO_SPEECH = 0.3    # share of speech in the segment's time from which the phrase counts as real
SR = 16000
FRAME = 0.05

# Adaptive load: keeps the Mac usable during long runs. It slows down only on real heat
# or memory shortage, not preventively.
SERIOUS, CRITICAL = 2, 3          # ProcessInfo.thermalState: 0 nominal, 1 fair, 2 serious, 3 critical
PRESSURE_WARN, PRESSURE_CRIT = 2, 4   # kern.memorystatus_vm_pressure_level: 1 green, 2 yellow, 4 red
CACHE_LIMIT = 2 << 30             # MLX cache; without a limit the process grew to ~10 GB

# ---------- output language ----------
# Files are written in the chosen language. Reading (--inputs, --join) accepts headings and
# file names in both, so a run in one language can be fixed and joined in the other.

STRINGS = {
    "cs": dict(
        dir="přepisy-podklady", raw="{stem} – surový.md", second="{stem} – druhý názor.md",
        diffs="{stem} – rozdíly.md", final="{stem} – přepis.md", subs_md="{stem} – titulky.md",
        fixdir="oprava", inputs_prefix="podklady", fixed_prefix="opraveno",
        part="Úsek", parts="Úseky", check="Ke kontrole", big="Velké rozdíly",
        other="Ostatní rozdíly", fixes="Opravy", unsure="Nejistá místa",
        none_n="žádné", none_f="žádná", yes="ano", no="ne", q="„{}“",
        silence="*[{a}–{b} ticho, do modelu nešlo]*",
        title_raw="{stem} – přepis (surový)", title_second="{stem} – přepis (druhý názor)",
        title_diffs="{stem} – rozdíly mezi přepisy", title_final="{stem} – přepis",
        raw_note="*Automatický přepis: Whisper {model}, jazyk {lang}, délka {dur}, úseky: {n}, "
                 "přeskočené ticho {quiet}, zpracování {elapsed}. Neopravený výstup modelu.*",
        diffs_note="*A = {a} (hlavní), B = {b} (druhý názor). Shoda slov {agree:.1%}, {n} rozdílů, "
                   "z toho {big} velkých (6+ slov). Velký rozdíl často znamená, že jeden model "
                   "vynechal nebo vymyslel kus textu.*",
        i_halluc="vyhozeno jako známá halucinace: „{text}“",
        i_outro_drop="vyhozeno jako halucinace do ticha (řeč {share:.0%} času): „{text}“",
        i_outro_keep="ponecháno, audio tam má řeč ({share:.0%} času), ale fráze bývá halucinace; "
                     "ověř v druhém názoru a titulcích: „{text}“",
        i_rate="{c} slov na {a} s řeči (obvykle ~{exp}), pravděpodobně vypadlý nebo vymyšlený text",
        i_silent="{c} slov v okně, kde je jen ~{a:.0f} s řeči, pravděpodobně text vymyšlený do ticha",
        i_repeat="zopakovaná věta „{sent}“",
        i_loop_n="{n} segmentů, ",
        i_loop="opakující se nebo nesrozumitelný text {a}–{b} ({n}např. „{sample}“)",
        i_unsure="model si nebyl jistý: „{text}“",
        i_skipped="přeskočeno ticho {a}–{b} ({sec} s), do modelu nešlo; ověř v nahrávce, "
                  "že tam nikdo nemluví",
        p_wait="… čekám, až doběhne jiný přepis",
        p_hot="Mac je kriticky horký", p_mem="dochází paměť",
        p_stop="⏸ {why}, přepis stojí, dokud se to nezlepší",
        p_slow="⏸ Mac je horký, zpomaluji: pauza po každém 30s okně",
        p_full="▶ Mac je v pořádku, zase naplno",
        p_cached="  {model}: {done}/{n} úseků z cache",
        p_eta=", tímto modelem zbývá ~{left}",
        p_chunk="  {model}: úsek {i}/{n} ({s}–{e}) za {el}{eta}",
        p_start="→ {name}  ({dur}, úseky: {n}, přeskočené ticho {quiet})",
        p_model="  {model}: {segs} segmentů, {issues} ke kontrole, {el}",
        p_diffs="✓ {out2}\n✓ {out3}  (shoda {agree:.1%}, {n} rozdílů)",
        e_no_raw="Chybí {f}. Nejdřív pusť přepis.",
        e_one_part="Nahrávka má jen jeden úsek, oprav ji přímo bez podkladů.",
        sub_note=", posunuté o {sign}{shift} na čas nahrávky (odhad z {m} shod)",
        h_inputs="# Podklady pro úseky {a}–{b} ({lo}–{hi})",
        h_A="# A) HLAVNÍ PŘEPIS", h_B="# B) DRUHÝ NÁZOR", h_C="# C) ROZDÍLY A vs. B",
        h_D="# D) AUTOMATICKÉ NÁLEZY", h_E="# E) TITULKY (slabý zdroj, chybují jinde než Whisper{note})",
        p_input="✓ {name}  ({w} slov)",
        p_inputs="→ {out}\n  skupiny {groups}, titulky: {subs}. Agent zapíše opravu do "
                 "{fixed}-A-B.md vedle podkladů.",
        e_no_fixed="V {d} nejsou žádné soubory {p}-*.md.",
        e_exists="{name} už existuje, nepřepisuji ho. Přejmenuj ho, pokud ho chceš nahradit.",
        e_format="{name}: chybí sekce „### {fixes}“ a „### {unsure}“ (formát v pravidlech opravy, fixing.md).",
        e_missing="Chybí úseky {m}, přepis by nebyl celý.",
        used_second="large-v3-turbo (druhý názor)", used_subs="titulky (třetí zdroj)",
        final_note="*Opravený přepis: {used}, oprava Claude {date}. Délka {dur}, úseků {n}. "
                   "Nejistá místa jsou v textu označená [?]. Surové přepisy jsou v `{dir}/`.*",
        p_joined="✓ {target}\n  opravy {f}, nejistá místa {u}, časové značky {got}/{exp}{warn}",
        warn="  ⚠ nesedí, zkontroluj",
        e_nofile="Soubor neexistuje: {f}",
        h_desc="Lokální přepis audia/videa (mlx-whisper).",
        h_single="jen hlavní přepis, bez druhého názoru",
        h_fast="jen rychlý přepis modelem turbo",
        h_rerun="ignorovat uložený přepis a přepsat znovu",
        h_lang="jazyk nahrávky (default {d})",
        h_out="jazyk názvů souborů, nadpisů a hlášek: cs nebo en (default {d})",
        h_prompt="jména a pojmy; působí jen na prvních 30 s každého úseku",
        h_inputs_arg="podklady pro opravu po skupinách úseků (bez zadání po 3)",
        h_join="spojit opravené části do '<název> – přepis.md'",
    ),
    "en": dict(
        dir="transcribe-work", raw="{stem} – raw.md", second="{stem} – second opinion.md",
        diffs="{stem} – differences.md", final="{stem} – transcript.md", subs_md="{stem} – subtitles.md",
        fixdir="fix", inputs_prefix="input", fixed_prefix="fixed",
        part="Part", parts="Parts", check="To check", big="Large differences",
        other="Other differences", fixes="Fixes", unsure="Uncertain spots",
        none_n="none", none_f="none", yes="yes", no="no", q="\"{}\"",
        silence="*[{a}–{b} silence, not sent to the model]*",
        title_raw="{stem} – transcript (raw)", title_second="{stem} – transcript (second opinion)",
        title_diffs="{stem} – differences between transcripts", title_final="{stem} – transcript",
        raw_note="*Automatic transcript: Whisper {model}, language {lang}, length {dur}, parts: {n}, "
                 "skipped silence {quiet}, processing {elapsed}. Unfixed model output.*",
        diffs_note="*A = {a} (main), B = {b} (second opinion). Word agreement {agree:.1%}, "
                   "{n} differences, {big} of them large (6+ words). A large difference often "
                   "means that one model left out or invented a piece of text.*",
        i_halluc="removed as a known hallucination: \"{text}\"",
        i_outro_drop="removed as a hallucination in silence (speech {share:.0%} of the time): \"{text}\"",
        i_outro_keep="kept, the audio has speech there ({share:.0%} of the time), but the phrase is "
                     "often a hallucination; check in the second opinion and subtitles: \"{text}\"",
        i_rate="{c} words in {a} s of speech (usually ~{exp}), probably missing or invented text",
        i_silent="{c} words in a window with only ~{a:.0f} s of speech, probably text invented in silence",
        i_repeat="repeated sentence \"{sent}\"",
        i_loop_n="{n} segments, ",
        i_loop="repeating or unclear text {a}–{b} ({n}e.g. \"{sample}\")",
        i_unsure="the model was not sure: \"{text}\"",
        i_skipped="skipped silence {a}–{b} ({sec} s), not sent to the model; check in the recording "
                  "that nobody speaks there",
        p_wait="… waiting for another transcription to finish",
        p_hot="the Mac is critically hot", p_mem="memory is running out",
        p_stop="⏸ {why}, transcription paused until it gets better",
        p_slow="⏸ the Mac is hot, slowing down: a pause after each 30 s window",
        p_full="▶ the Mac is fine, full speed again",
        p_cached="  {model}: {done}/{n} parts from cache",
        p_eta=", ~{left} left with this model",
        p_chunk="  {model}: part {i}/{n} ({s}–{e}) in {el}{eta}",
        p_start="→ {name}  ({dur}, parts: {n}, skipped silence {quiet})",
        p_model="  {model}: {segs} segments, {issues} to check, {el}",
        p_diffs="✓ {out2}\n✓ {out3}  (agreement {agree:.1%}, {n} differences)",
        e_no_raw="{f} is missing. Run the transcription first.",
        e_one_part="The recording has only one part, fix it directly without inputs.",
        sub_note=", shifted by {sign}{shift} to the recording's time (estimated from {m} matches)",
        h_inputs="# Inputs for parts {a}–{b} ({lo}–{hi})",
        h_A="# A) MAIN TRANSCRIPT", h_B="# B) SECOND OPINION", h_C="# C) DIFFERENCES A vs. B",
        h_D="# D) AUTOMATIC FINDINGS", h_E="# E) SUBTITLES (weak source, wrong in other places than Whisper{note})",
        p_input="✓ {name}  ({w} words)",
        p_inputs="→ {out}\n  groups {groups}, subtitles: {subs}. The agent writes the fix to "
                 "{fixed}-A-B.md next to the inputs.",
        e_no_fixed="There are no {p}-*.md files in {d}.",
        e_exists="{name} already exists, not overwriting it. Rename it if you want to replace it.",
        e_format="{name}: the sections \"### {fixes}\" and \"### {unsure}\" are missing "
                 "(format in the skill's fixing rules).",
        e_missing="Parts {m} are missing, the transcript would not be complete.",
        used_second="large-v3-turbo (second opinion)", used_subs="subtitles (third source)",
        final_note="*Fixed transcript: {used}, fixed by Claude {date}. Length {dur}, parts {n}. "
                   "Uncertain spots are marked [?] in the text. Raw transcripts are in `{dir}/`.*",
        p_joined="✓ {target}\n  fixes {f}, uncertain spots {u}, time marks {got}/{exp}{warn}",
        warn="  ⚠ do not match, check",
        e_nofile="File does not exist: {f}",
        h_desc="Local transcription of audio/video (mlx-whisper).",
        h_single="only the main transcript, no second opinion",
        h_fast="only a fast transcript with the turbo model",
        h_rerun="ignore the saved transcript and transcribe again",
        h_lang="language of the recording (default {d})",
        h_out="language of file names, headings and messages: cs or en (default {d})",
        h_prompt="names and terms; affects only the first 30 s of each part",
        h_inputs_arg="inputs for fixing by groups of parts (default: 3 parts per group)",
        h_join="join the fixed parts into '<name> – transcript.md'",
    ),
}
T = STRINGS[DEFAULT_LANG]


def t(key, **kw):
    return T[key].format(**kw)


def any_of(key):
    """Regex group that matches the string `key` in any output language."""
    return "(?:" + "|".join(re.escape(STRINGS[l][key]) for l in STRINGS) + ")"


PART = any_of("part")


def first_file(folder, key, stem):
    """The file `key` in the chosen language, else in the other one, else the chosen one."""
    names = [STRINGS[l][key].format(stem=stem) for l in [*(x for x in STRINGS if STRINGS[x] is T),
                                                         *(x for x in STRINGS if STRINGS[x] is not T)]]
    return next((folder / n for n in names if (folder / n).is_file()), folder / names[0])


def work_dir(path):
    """The work folder next to the source: an existing one in any language, else the chosen one."""
    for d in [T["dir"], *(STRINGS[l]["dir"] for l in STRINGS)]:
        if (path.parent / d).is_dir():
            return path.parent / d
    return path.parent / T["dir"]


def load_audio(path: Path):
    import numpy as np, imageio_ffmpeg
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-loglevel", "error", "-i", str(path),
           "-vn", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def ts(sec: float) -> str:
    h, rem = divmod(int(sec), 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def offline_if_cached(repos):
    """When the models are downloaded, keep the library off the network. Otherwise it asks
    Hugging Face for a new model version every time it loads one."""
    hub = Path(os.environ.get("HF_HUB_CACHE")
               or Path(os.environ.get("HF_HOME", Path.home() / ".cache/huggingface")) / "hub")
    snaps = [hub / f"models--{r.replace('/', '--')}" / "snapshots" for r in repos]
    if all(s.is_dir() and any(s.iterdir()) for s in snaps):
        os.environ.setdefault("HF_HUB_OFFLINE", "1")


def one_at_a_time():
    """Only one run may transcribe on the Mac. Two large-v3 runs fight over one GPU, are not
    faster, take ~20 GB RAM and make the Mac hot and laggy.
    The next run waits here. The system releases the lock itself, even when a run crashes."""
    import fcntl
    lock = Path.home() / ".cache" / "transcribe.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    f = open(lock, "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print(t("p_wait"), file=sys.stderr)
        fcntl.flock(f, fcntl.LOCK_EX)
    return f


# ---------- adaptive load ----------

def thermal_state():
    """ProcessInfo.thermalState through the Objective-C runtime, no Swift and no new package.
    A query costs ~2 µs, so it can run after every 30 s window. Returns 0 outside macOS."""
    try:
        objc = ctypes.cdll.LoadLibrary(ctypes.util.find_library("objc"))
        ctypes.cdll.LoadLibrary("/System/Library/Frameworks/Foundation.framework/Foundation")
        objc.objc_getClass.restype = objc.sel_registerName.restype = ctypes.c_void_p
        send = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(("objc_msgSend", objc))
        send_long = ctypes.CFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p)(("objc_msgSend", objc))
        info = send(objc.objc_getClass(b"NSProcessInfo"), objc.sel_registerName(b"processInfo"))
        sel = objc.sel_registerName(b"thermalState")
        return lambda: send_long(info, sel)
    except (OSError, AttributeError, TypeError):
        return lambda: 0


def memory_pressure():
    """Memory pressure as in Activity Monitor. Swap is not measured, it fills up even with one run."""
    libc = ctypes.CDLL(None)

    def level():
        v, n = ctypes.c_int(1), ctypes.c_size_t(4)
        libc.sysctlbyname(b"kern.memorystatus_vm_pressure_level", ctypes.byref(v), ctypes.byref(n), None, 0)
        return v.value
    return level


class Throttle:
    """After each 30 s model window, checks heat and memory:
    - serious → a pause as long as the work on the window (~2× slower), full speed again at fair
    - critical or red memory → stop until the Mac recovers; the model stays loaded
    - yellow memory → empty the MLX cache
    Same rules by day and by night. Every change is announced with one line of output."""

    def __init__(self, thermal, pressure, clear_cache, sleep=time.sleep):
        self.thermal, self.pressure, self.clear, self.sleep = thermal, pressure, clear_cache, sleep
        self.state = "full"

    def say(self, state, msg):
        if state != self.state:
            print(f"  {msg}", file=sys.stderr)
            self.state = state

    def after_window(self, worked):
        if self.pressure() >= PRESSURE_WARN:
            self.clear()
        if self.thermal() >= CRITICAL or self.pressure() >= PRESSURE_CRIT:
            why = t("p_hot") if self.thermal() >= CRITICAL else t("p_mem")
            self.say("stop", t("p_stop", why=why))
            while self.thermal() >= CRITICAL or self.pressure() >= PRESSURE_CRIT:
                self.clear()
                self.sleep(10)
        if self.thermal() >= SERIOUS:
            self.say("slow", t("p_slow"))
            self.sleep(worked)
        else:
            self.say("full", t("p_full"))


def install_throttle():
    """Wraps decoding in mlx-whisper, which runs in 30 s windows, so the run can slow down
    inside a 10 min part and not only between parts."""
    import mlx.core as mx
    from mlx_whisper import whisper
    mx.set_cache_limit(CACHE_LIMIT)
    th = Throttle(thermal_state(), memory_pressure(), mx.clear_cache)
    decode = whisper.Whisper.decode

    def throttled(self, *a, **k):
        t0 = time.time()
        r = decode(self, *a, **k)
        th.after_window(time.time() - t0)
        return r
    whisper.Whisper.decode = throttled


def speech_share(active, start, end):
    """Share of speech (by loudness of the whole recording) in the time start–end."""
    a, b = int(start / FRAME), max(int(end / FRAME), int(start / FRAME) + 1)
    part = active[a:b]
    return float(part.mean()) if len(part) else 0.0


def run_model(audio, offset, cfg, lang, prompt, active):
    import mlx_whisper
    opts = {k: v for k, v in cfg.items() if k != "name"}
    t0 = time.time()
    r = mlx_whisper.transcribe(audio, language=lang, initial_prompt=prompt, verbose=None, **opts)
    segs, dropped = [], []
    for s in r["segments"]:
        text = s["text"].strip()
        if not text:
            continue
        start, end = s["start"] + offset, s["end"] + offset
        if HALLUCINATIONS.search(text):
            dropped.append((start, t("i_halluc", text=text)))
            continue
        if OUTROS.search(text):
            share = speech_share(active, start, end)
            if share < OUTRO_SPEECH:
                dropped.append((start, t("i_outro_drop", share=share, text=text)))
                continue
            dropped.append((start, t("i_outro_keep", share=share, text=text)))
        segs.append(dict(start=start, end=end, text=text,
                         avg_logprob=s.get("avg_logprob", 0),
                         compression_ratio=s.get("compression_ratio", 0)))
    return segs, dropped, time.time() - t0


# ---------- cutting into parts ----------

def frame_rms(audio):
    import numpy as np
    f = int(FRAME * SR)
    n = len(audio) // f
    return np.sqrt((audio[: n * f].reshape(n, f) ** 2).mean(axis=1))


def runs(mask):
    """Continuous runs of True as index pairs (start, end)."""
    import numpy as np
    d = np.diff(np.concatenate(([0], mask.astype(np.int8), [0])))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def plan(audio):
    """Parts to transcribe and skipped silence, both as (start, end) in seconds.
    Cuts are made in a pause, so no word is split between two parts and no overlap is needed."""
    import numpy as np
    dur = len(audio) / SR
    rms = frame_rms(audio)
    p90 = np.percentile(rms, 90) if len(rms) else 0
    if p90 == 0:
        return [], [(0.0, dur)] if dur else []
    # A careful threshold for skipping (-30 dB below loud speech): dropping a quiet remark
    # is worse than giving the model some silence. A pause to cut in is
    # found at -20 dB.
    quiet = rms <= p90 * 0.03
    pause = rms <= p90 * 0.1
    skipped = []
    for a, b in runs(quiet):
        if (b - a) * FRAME >= SKIP:
            s = 0.0 if a == 0 else a * FRAME + PAD
            e = dur if b == len(rms) else b * FRAME - PAD
            skipped.append((s, e))
    regions, t0 = [], 0.0
    for s, e in skipped:
        if s > t0:
            regions.append((t0, s))
        t0 = e
    if t0 < dur:
        regions.append((t0, dur))
    chunks = []
    for s, e in regions:
        while e - s > CHUNK * 1.5:
            target = s + CHUNK
            lo, hi = int((target - SEARCH) / FRAME), int((target + SEARCH) / FRAME)
            best = max(runs(pause[lo:hi]), key=lambda r: r[1] - r[0], default=None)
            cut = (lo + (best[0] + best[1]) / 2) * FRAME if best else target
            chunks.append((s, cut))
            s = cut
        chunks.append((s, e))
    return chunks, skipped


def chunk_key(s, e):
    return f"{s:.2f}-{e:.2f}"


# ---------- checks ----------

def speech_mask(audio):
    """Frames of FRAME length with speech: loudness above -20 dB below loud speech of the recording."""
    import numpy as np
    rms = frame_rms(audio)
    return rms > (np.percentile(rms, 90) * 0.1 if len(rms) else 0)


def speech_seconds(audio, win=30.0):
    """How many seconds of each window are speech (by loudness, relative to the recording)."""
    active = speech_mask(audio)
    per = int(win / FRAME)
    return [active[i:i + per].sum() * FRAME for i in range(0, len(active), per)]


def words_per_window(segs, n_win, win=30.0):
    counts = [0.0] * n_win
    for s in segs:
        words = len(s["text"].split())
        dur = max(s["end"] - s["start"], 0.1)
        # words spread evenly over the segment's duration
        tt, step = s["start"], dur / max(words, 1)
        for _ in range(words):
            i = int(tt // win)
            if 0 <= i < n_win:
                counts[i] += 1
            tt += step
    return counts


def rate_gaps(act, segs, win=30.0):
    """Windows where the audio has speech but the transcript has far fewer words = probably
    missing text. A hallucination has high model confidence, so a confidence check misses it;
    this one does not."""
    cnt = words_per_window(segs, len(act), win)
    rates = [c / a for c, a in zip(cnt, act) if a > 10]
    if not rates:
        return []
    med = statistics.median(rates)
    out = []
    for i, (c, a) in enumerate(zip(cnt, act)):
        if a > 10 and c < 0.5 * med * a:
            out.append((i * win, t("i_rate", c=int(c), a=int(a), exp=int(med * a))))
    return out


def silent_words(act, segs, win=30.0):
    """The opposite of rate_gaps: words in a window where almost nobody speaks = text invented
    in silence (for example paragraphs of "Thank you for watching!", which rate_gaps does not see)."""
    cnt = words_per_window(segs, len(act), win)
    return [(i * win, t("i_silent", c=int(c), a=a))
            for i, (c, a) in enumerate(zip(cnt, act)) if a < 3 and c > 5]


def norm(s):
    return re.sub(r"[^\w ]", "", s.lower()).strip()


def repeats(segs):
    """The same sentence (5+ words) twice within a minute = a typical Whisper loop."""
    seen, out = [], []
    for s in segs:
        for sent in re.split(r"(?<=[.?!…])\s+", s["text"]):
            n = norm(sent)
            if len(n.split()) < 5:
                continue
            if any(n == p and s["start"] - tt < 60 for tt, p in seen):
                out.append((s["start"], t("i_repeat", sent=sent)))
            seen.append((s["start"], n))
    return out


def low_confidence(segs):
    """mlx-whisper computes the compression ratio for the whole 30 s window and gives it to
    every segment in it. One loop ("..." ×50) therefore showed up as dozens of findings.
    Segments within 30 s of each other are reported as one place."""
    out, run = [], []

    def flush():
        if run:
            a, b = run[0], run[-1]
            sample = statistics.mode(s["text"] for s in run)
            n = t("i_loop_n", n=len(run)) if len(run) > 1 else ""
            out.append((a["start"], t("i_loop", a=ts(a["start"]), b=ts(b["end"]), n=n,
                                      sample=sample[:80])))
            run.clear()

    for s in segs:
        if s["compression_ratio"] > 2.2:
            if run and s["start"] - run[-1]["end"] > 30:
                flush()
            run.append(s)
        elif s["avg_logprob"] < -0.8:
            out.append((s["start"], t("i_unsure", text=s["text"])))
    flush()
    return out


# ---------- comparison ----------

def words_with_time(segs):
    out = []
    for s in segs:
        ws = s["text"].split()
        step = (s["end"] - s["start"]) / max(len(ws), 1)
        out += [(s["start"] + i * step, w) for i, w in enumerate(ws)]
    return out


def compare(a_segs, b_segs, ctx=4):
    A, B = words_with_time(a_segs), words_with_time(b_segs)
    na, nb = [norm(w) for _, w in A], [norm(w) for _, w in B]
    sm = difflib.SequenceMatcher(None, na, nb, autojunk=False)
    diffs = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        big = max(i2 - i1, j2 - j1) >= 6
        tt = A[min(i1, len(A) - 1)][0] if A else 0
        left = " ".join(w for _, w in A[max(0, i1 - ctx):i1])
        right = " ".join(w for _, w in A[i2:i2 + ctx])
        diffs.append((tt, big, left, " ".join(w for _, w in A[i1:i2]),
                      " ".join(w for _, w in B[j1:j2]), right))
    matched = sum(b.size for b in sm.get_matching_blocks())
    return diffs, matched, len(na) + len(nb)


# ---------- output ----------

def paragraphs(segs):
    """Paragraphs of ~60 s, broken at the end of a sentence, so a place can be found in the recording."""
    paras, cur, start = [], [], None
    for i, s in enumerate(segs):
        if start is None:
            start = s["start"]
        cur.append(s["text"])
        if i == len(segs) - 1 or (s["end"] - start >= 60 and cur[-1][-1:] in ".?!…"):
            paras.append((start, " ".join(cur)))
            cur, start = [], None
    return [f"**[{ts(a)}]** {x}\n" for a, x in paras]


def body(chunks, per, skipped):
    """The transcript by parts with headings (fixing is split between subagents by them) and
    a mark at every skipped silence. A short recording in one part gets no heading."""
    lines, pending = [], list(skipped)
    for i, ((s, e), c) in enumerate(zip(chunks, per), 1):
        while pending and pending[0][0] < s + 0.01:
            a, b = pending.pop(0)
            lines += [t("silence", a=ts(a), b=ts(b)), ""]
        if len(chunks) > 1:
            lines += [f"## {T['part']} {i} ({ts(s)}–{ts(e)})", ""]
        lines += paragraphs(c["segs"])
    for a, b in pending:
        lines += [t("silence", a=ts(a), b=ts(b)), ""]
    return lines


def write_transcript(path, title, cfg, lang, dur, elapsed, chunks, per, skipped, issues):
    quiet = sum(e - s for s, e in skipped)
    lines = [f"# {title}", "",
             t("raw_note", model=cfg["name"], lang=lang, dur=ts(dur), n=len(chunks),
               quiet=ts(quiet), elapsed=ts(elapsed)), ""]
    lines += body(chunks, per, skipped)
    if issues:
        lines += ["---", "", f"## {T['check']}", ""]
        lines += [f"- [{ts(tt)}] {why}" for tt, why in sorted(issues)]
    path.write_text("\n".join(lines) + "\n")


def write_diffs(path, stem, chunks, diffs, agree, names):
    big = [d for d in diffs if d[2]]
    lines = [f"# {t('title_diffs', stem=stem)}", "",
             t("diffs_note", a=names[0], b=names[1], agree=agree, n=len(diffs), big=len(big)), ""]

    def item(d):
        _, tt, _, l, a, b, r = d
        return f"- [{ts(tt)}] …{l} **A:** {T['q'].format(a or '∅')} **B:** {T['q'].format(b or '∅')} {r}…"

    if big:
        lines += [f"## {T['big']}", ""] + [item(d) for d in big] + [""]
    rest = [d for d in diffs if not d[2]]
    if rest:
        lines += [f"## {T['other']}", ""]
        for i, (s, e) in enumerate(chunks, 1):
            mine = [d for d in rest if d[0] == i]
            if mine and len(chunks) > 1:
                lines += [f"### {T['part']} {i} ({ts(s)}–{ts(e)})", ""]
            lines += [item(d) for d in mine] + ([""] if mine else [])
    path.write_text("\n".join(lines) + "\n")


def transcribe_chunks(path, audio, chunks, cfg, args, outdir):
    """Transcribes all parts with one model. Each finished part is saved to the cache at once,
    so a crash does not throw away hours of work (a whole recording can take an hour).
    A new run continues from the first unfinished part."""
    cache = outdir / f".{path.stem}.{cfg['name']}.{args.lang}.json"
    st = path.stat()
    key = dict(size=st.st_size, mtime=st.st_mtime, prompt=args.prompt, cfg=cfg, plan=PLAN_VERSION)
    data = json.loads(cache.read_text()) if cache.exists() and not args.rerun else {}
    done = data.get("chunks", {}) if data.get("key") == key else {}
    todo = [c for c in chunks if chunk_key(*c) not in done]
    if len(todo) < len(chunks):
        print(t("p_cached", model=cfg["name"], done=len(chunks) - len(todo), n=len(chunks)),
              file=sys.stderr)
    spent = heard = 0.0
    active = speech_mask(audio) if todo else None
    for s, e in todo:
        segs, dropped, el = run_model(audio[int(s * SR):int(e * SR)], s, cfg, args.lang, args.prompt,
                                      active)
        done[chunk_key(s, e)] = dict(segs=segs, dropped=dropped, elapsed=el)
        tmp = cache.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(key=key, chunks=done), ensure_ascii=False))
        tmp.replace(cache)
        # Only parts over a minute count for the estimate: for a few seconds of audio the
        # model loading outweighs the work and the estimate would show tens of extra minutes.
        if e - s >= 60:
            spent, heard = spent + el, heard + (e - s)
        left = sum(b - a for a, b in todo if a > s)
        eta = t("p_eta", left=ts(left * spent / heard)) if heard and left else ""
        n = chunks.index((s, e)) + 1
        print(t("p_chunk", model=cfg["name"], i=n, n=len(chunks), s=ts(s), e=ts(e), el=ts(el), eta=eta),
              file=sys.stderr)
    return [done[chunk_key(*c)] for c in chunks]


def process(path: Path, args):
    audio = load_audio(path)
    dur = len(audio) / SR
    outdir = work_dir(path)
    outdir.mkdir(exist_ok=True)
    chunks, skipped = plan(audio)
    print(t("p_start", name=path.name, dur=ts(dur), n=len(chunks),
            quiet=ts(sum(e - s for s, e in skipped))), file=sys.stderr)
    act = speech_seconds(audio)
    configs = [FAST] if args.fast else [PRIMARY] if args.single else [PRIMARY, SECOND]
    results = []
    for cfg in configs:
        per = transcribe_chunks(path, audio, chunks, cfg, args, outdir)
        segs = [x for c in per for x in c["segs"]]
        elapsed = sum(c["elapsed"] for c in per)
        issues = [tuple(d) for c in per for d in c["dropped"]]
        issues += [(s, t("i_skipped", a=ts(s), b=ts(e), sec=int(e - s))) for s, e in skipped]
        issues += rate_gaps(act, segs) + silent_words(act, segs) + repeats(segs) + low_confidence(segs)
        results.append((cfg, per, segs, issues, elapsed))
        print(t("p_model", model=cfg["name"], segs=len(segs), issues=len(issues), el=ts(elapsed)),
              file=sys.stderr)

    cfg, per, segs, issues, elapsed = results[0]
    main_out = outdir / t("raw", stem=path.stem)
    write_transcript(main_out, t("title_raw", stem=path.stem), cfg, args.lang, dur, elapsed,
                     chunks, per, skipped, issues)
    print(f"✓ {main_out}", file=sys.stderr)
    if len(results) == 2:
        cfg2, per2, segs2, issues2, el2 = results[1]
        out2 = outdir / t("second", stem=path.stem)
        write_transcript(out2, t("title_second", stem=path.stem), cfg2, args.lang, dur, el2,
                         chunks, per2, skipped, issues2)
        # Compared part by part: both models got the same parts, so a difference cannot spill
        # over a boundary and a large difference can be found by its part.
        diffs, matched, total = [], 0, 0
        for i, (c1, c2) in enumerate(zip(per, per2), 1):
            d, m, tot = compare(c1["segs"], c2["segs"])
            diffs += [(i,) + x for x in d]
            matched, total = matched + m, total + tot
        agree = 2 * matched / total if total else 1.0
        out3 = outdir / t("diffs", stem=path.stem)
        write_diffs(out3, path.stem, chunks, diffs, agree, (cfg["name"], cfg2["name"]))
        print(t("p_diffs", out2=out2, out3=out3, agree=agree, n=len(diffs)), file=sys.stderr)


# ---------- fixing in parts ----------
# Subagents fix a long recording ~3 parts each (SKILL.md, step 5). Each gets one file with only
# its parts from all sources, so it does not read whole transcripts.

def secs(x):
    return sum(float(v) * 60 ** i for i, v in enumerate(reversed(x.replace(",", ".").split(":"))))


def sections(text, level):
    """{N: text} by the "Part N" headings of the given level; a section ends at another heading or "---"."""
    out = {}
    for part in re.split(rf"^(?={level} {PART} )", text, flags=re.M):
        m = re.match(rf"{level} {PART} (\d+)", part)
        if m:
            out[int(m[1])] = re.split(rf"^(?:---\s*$|##+ (?!{PART}))", part, flags=re.M)[0].strip()
    return out


def after_heading(text, key):
    """Text after the "## <key>" heading in any language, or "" when it is missing."""
    m = re.search(rf"^## {any_of(key)}\s*$", text, re.M)
    return text[m.end():] if m else ""


def span(heading):
    m = re.search(r"\(([\d:]+)–([\d:]+)\)", heading)
    return secs(m[1]), secs(m[2])


def timed_lines(text, lo, hi):
    """Lines "- [time] …" from the range, with a minute of margin around the edges."""
    return [l for l in text.splitlines()
            if (m := re.match(r"- \[([\d:]+)\]", l)) and lo - 60 <= secs(m[1]) < hi + 60]


def subtitles(path, lang):
    """Subtitles next to the recording as [(time, text)]. They are weak, but wrong in other
    places than Whisper, so they decide disputes between the two transcripts."""
    d, stem = path.parent, glob.escape(path.stem)
    cands = [d / f"{path.stem}.{lang}.vtt", *sorted(d.glob(f"{stem}*.vtt")),
             *sorted(d.glob(f"{stem}*.srt")), *(d / STRINGS[l]["subs_md"].format(stem=path.stem)
                                                for l in STRINGS)]
    f = next((c for c in cands if c.is_file()), None)
    if not f:
        return []
    text, cues = f.read_text(errors="replace"), []
    if f.suffix == ".md":
        for l in text.splitlines():
            if m := re.match(r"\W*\[([\d:]+)\]\W*(.+)", l):
                cues.append((secs(m[1]), m[2].strip()))
        return cues
    for m in re.finditer(r"((?:\d+:)?\d\d:\d\d[.,]\d+) --> [^\n]+\n(.+?)(?:\n\s*\n|\Z)", text, re.S):
        txt = " ".join(re.sub(r"<[^>]+>", "", m[2]).split())
        if txt and (not cues or cues[-1][1] != txt):
            cues.append((secs(m[1]), txt))
    return cues


def timed_words(items):
    """[(time, text)] → [(time, word)]: a word's time is spread between the paragraph's start and the next."""
    out = []
    for i, (tt, text) in enumerate(items):
        words = [w for w in norm(text).split() if w]
        nxt = items[i + 1][0] if i + 1 < len(items) else tt + 0.4 * len(words)
        step = max(nxt - tt, 0) / max(len(words), 1)
        out += [(tt + j * step, w) for j, w in enumerate(words)]
    return out


def subtitle_offset(raw, cues):
    """How many seconds to shift the subtitles so they match the recording's time, and from how
    many matches. Subtitles downloaded with a video are often shifted (for example when the
    video on the web starts with an intro). The shift is estimated from word triples that
    occur exactly once in both the transcript and the subtitles: the difference of their times
    is nearly the same for all of them."""
    paras = [(secs(m[1]), m[2]) for m in re.finditer(r"^\*\*\[([\d:]+)\]\*\*\s*(.+)$", raw, re.M)]

    def unique_trigrams(words):
        seen = {}
        for i in range(len(words) - 2):
            seen.setdefault(tuple(w for _, w in words[i:i + 3]), []).append(words[i][0])
        return {k: v[0] for k, v in seen.items() if len(v) == 1}

    a, b = unique_trigrams(timed_words(paras)), unique_trigrams(timed_words(cues))
    deltas = [a[k] - b[k] for k in a.keys() & b.keys()]
    if len(deltas) < 20:
        return 0.0, len(deltas)
    med = statistics.median(deltas)
    close = [d for d in deltas if abs(d - med) <= 20]
    # When the matches do not agree on one shift, the subtitles probably belong to another
    # version of the video: do not move them.
    if len(close) < 0.5 * len(deltas):
        return 0.0, len(close)
    return statistics.median(close), len(close)


def parse_groups(spec, n):
    """"1-3,4-6" → [(1, 3), (4, 6)]. Without a spec 3 parts each; a lone last part joins the previous group."""
    if spec != "auto":
        return [tuple(int(x) for x in g.split("-")) if "-" in g else (int(g), int(g))
                for g in spec.split(",")]
    g = [(a, min(a + 2, n)) for a in range(1, n + 1, 3)]
    if len(g) > 1 and g[-1][0] == g[-1][1]:
        g[-2:] = [(g[-2][0], n)]
    return g


def make_inputs(path, args):
    src = work_dir(path)
    main_f = first_file(src, "raw", path.stem)
    if not main_f.is_file():
        sys.exit(t("e_no_raw", f=main_f))
    raw = main_f.read_text()
    A = sections(raw, "##")
    if len(A) < 2:
        sys.exit(t("e_one_part"))
    second, diff_f = first_file(src, "second", path.stem), first_file(src, "diffs", path.stem)
    B = sections(second.read_text(), "##") if second.is_file() else {}
    diffs = diff_f.read_text() if diff_f.is_file() else ""
    big = after_heading(diffs, "big").split("\n## ", 1)[0]
    D = sections(diffs, "###")
    check = after_heading(raw, "check")
    subs = subtitles(path, args.lang)
    shift, matches = subtitle_offset(raw, subs) if subs else (0.0, 0)
    # A shift under 5 s is ignored: subtitles are taken in the part's window ±5 s, so it would change nothing.
    shifted = abs(shift) >= 5
    if shifted:
        subs = [(tt + shift, x) for tt, x in subs]
    sub_note = (t("sub_note", sign="-" if shift < 0 else "+", shift=ts(abs(shift)), m=matches)
                if shifted else "")
    groups = parse_groups(args.inputs, len(A))
    out = src / T["fixdir"]
    out.mkdir(exist_ok=True)
    for a, b in groups:
        lo, hi = span(A[a].splitlines()[0])[0], span(A[b].splitlines()[0])[1]
        rng = range(a, b + 1)
        parts = [t("h_inputs", a=a, b=b, lo=ts(lo), hi=ts(hi)), T["h_A"], *[A[i] for i in rng]]
        if B:
            parts += [T["h_B"], *[B[i] for i in rng if i in B]]
        if diffs:
            parts += [T["h_C"], f"## {T['big']}",
                      "\n".join(timed_lines(big, lo, hi)) or T["none_n"], *[D[i] for i in rng if i in D]]
        parts += [T["h_D"], "\n".join(timed_lines(check, lo, hi)) or T["none_n"]]
        if subs:
            parts += [t("h_E", note=sub_note),
                      "\n".join(f"[{ts(tt)}] {x}" for tt, x in subs if lo - 5 <= tt < hi + 5)]
        f = out / f"{T['inputs_prefix']}-{a}-{b}.md"
        f.write_text("\n\n".join(parts) + "\n")
        print(t("p_input", name=f.name, w=len(f.read_text().split())), file=sys.stderr)
    print(t("p_inputs", out=out, groups=",".join(f"{a}-{b}" for a, b in groups),
            subs=(T["yes"] + sub_note) if subs else T["no"], fixed=T["fixed_prefix"]), file=sys.stderr)


def join(path, args):
    src = work_dir(path)
    raw_f = first_file(src, "raw", path.stem)
    fixdirs = [src / STRINGS[l]["fixdir"] for l in STRINGS]
    prefixes = any_of("fixed_prefix")
    files = sorted({f for d in fixdirs if d.is_dir() for f in d.glob("*.md")
                    if re.match(rf"{prefixes}-\d+", f.name)},
                   key=lambda f: int(re.search(rf"{prefixes}-(\d+)", f.name)[1]))
    if not files:
        sys.exit(t("e_no_fixed", d=src / T["fixdir"], p=T["fixed_prefix"]))
    target = path.parent / t("final", stem=path.stem)
    if target.exists():
        # The finished transcript may have been edited by hand; joining must not silently overwrite it.
        sys.exit(t("e_exists", name=target.name))
    texts, fixes, unsure = [], [], []
    for f in files:
        s = f.read_text()
        m = re.search(rf"^### {any_of('fixes')}.*$", s, re.M)
        n = re.search(rf"^### {any_of('unsure')}.*$", s, re.M)
        if not (m and n and m.start() < n.start()):
            sys.exit(t("e_format", name=f.name, fixes=T["fixes"], unsure=T["unsure"]))
        g = re.search(rf"{prefixes}-([\d-]+)", f.name)[1].replace("-", "–")
        texts.append(s[:m.start()].strip())
        fixes.append((g, s[m.end():n.start()].strip()))
        unsure.append((g, s[n.end():].strip()))
    raw = raw_f.read_text()
    want = set(sections(raw, "##"))
    have = {int(x) for tx in texts for x in re.findall(rf"^## {PART} (\d+)", tx, re.M)}
    if want - have:
        sys.exit(t("e_missing", m=sorted(want - have)))
    dur = re.search(r"(?:délka|length) ([\d:]+)", raw)
    used = ["Whisper large-v3"]
    if first_file(src, "second", path.stem).is_file():
        used.append(T["used_second"])
    if subtitles(path, args.lang):
        used.append(T["used_subs"])
    out = [f"# {t('title_final', stem=path.stem)}",
           t("final_note", used=" + ".join(used), date=datetime.date.today(),
             dur=dur[1] if dur else "?", n=len(have), dir=src.name), *texts, f"## {T['fixes']}"]
    for g, x in fixes:
        out += [f"### {T['parts']} {g}", x or T["none_n"]]
    out.append(f"## {T['unsure']}")
    for g, x in unsure:
        out += [f"### {T['parts']} {g}", x or T["none_f"]]
    target.write_text("\n\n".join(out) + "\n")
    items = lambda parts: sum(1 for _, x in parts for l in x.splitlines() if l.startswith("- "))
    marks = lambda s: len(re.findall(r"^\*\*\[", s, re.M))
    got, exp = marks("\n".join(texts)), marks(raw)
    print(t("p_joined", target=target, f=items(fixes), u=items(unsure), got=got, exp=exp,
            warn="" if got == exp else T["warn"]), file=sys.stderr)


def main():
    global T
    d = DEFAULT_LANG
    p = argparse.ArgumentParser(description=T["h_desc"])
    p.add_argument("files", nargs="+", type=Path)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--single", action="store_true", help=T["h_single"])
    g.add_argument("--fast", action="store_true", help=T["h_fast"])
    p.add_argument("--rerun", action="store_true", help=T["h_rerun"])
    p.add_argument("--lang", default=d, help=t("h_lang", d=d))
    p.add_argument("--out-lang", default=d, choices=sorted(STRINGS), help=t("h_out", d=d))
    p.add_argument("--prompt", help=T["h_prompt"])
    g.add_argument("--inputs", dest="inputs", nargs="?", const="auto",
                   metavar="1-3,4-6", help=T["h_inputs_arg"])
    g.add_argument("--join", dest="join", action="store_true", help=T["h_join"])
    args = p.parse_args()
    T = STRINGS[args.out_lang]
    for f in args.files:
        if not f.is_file():
            sys.exit(t("e_nofile", f=f))
    if args.inputs or args.join:   # only file work, no model and no lock needed
        for f in args.files:
            (make_inputs if args.inputs else join)(f, args)
        return
    offline_if_cached([TURBO] if args.fast else [LARGE] if args.single else [LARGE, TURBO])
    lock = one_at_a_time()  # noqa: F841, holds the lock while the process runs
    install_throttle()
    for f in args.files:
        process(f, args)


if __name__ == "__main__":
    main()
