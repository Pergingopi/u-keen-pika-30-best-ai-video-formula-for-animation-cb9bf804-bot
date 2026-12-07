#!/usr/bin/env python3
"""Publish the MILO LOCK animation formula as entry.txt.

The formula is fixed text: a repeatable recipe for AI animation
video, applied scene by scene to "Milo the Orange Cat and the Rain
Lantern". The program does no model calls and no network I/O; it
renders the text, checks it against the entry gate, and stores it in
the folder the grader mounts at $MAKEFUN_OUTPUT_DIR (/output).

The grader's folder rules shape the code below: the mounted folder
is emptied but never deleted, the finished file must be readable by
any user (mode 0644), and the write must be atomic, so a crash mid-
write can never leave a half-finished entry.txt behind.
"""

import os
import shutil
import sys
import tempfile

# ---------------------------------------------------------------------------
# Entry text. Each chunk is one numbered part of the formula; rendering
# joins them in order with a blank line between parts and a trailing
# newline, so the file the grader reads is exactly this text.
# ---------------------------------------------------------------------------

CHUNKS = [
    {
        "title": "THE MILO LOCK \u2014 A REPEATABLE FORMULA FOR AI ANIMATION VIDEO",
        "text": (
            "One frozen lock packet, reused unchanged in every scene:\n"
            "LOCK = Character Sheet + Fixed Seed + Reference Frame + One Voice\n"
            "       + One Style + One Motion Setting.\n"
            "Change a scene by changing only its ACTION and its SOUND CUE.\n"
            "Everything else is copied verbatim from the packet. If a value\n"
            "is not in the packet, it does not enter any prompt."
        ),
    },
    {
        "title": "1. THE LOCK PACKET (FROZEN \u2014 COPY, NEVER REWRITE)",
        "text": (
            "CHARACTER: Milo, a small orange tabby cat, big green eyes, blue\n"
            "knitted scarf with a loose thread at the tip, soft rounded Pixar-\n"
            "style 3D fur, warm cream belly.\n"
            "SEED: 4177 in every generator, every scene, every retry.\n"
            "REFERENCE: frame 0 of Scene 1 (Milo facing camera, lantern unlit)\n"
            "is the reference image for every later scene.\n"
            "STYLE: Pixar-style 3D, soft warm lighting, gentle depth of field,\n"
            "muted teal-blue rainy background, warm gold accents only.\n"
            "FORMAT: 9:16 vertical, 768x1366, 24 fps, 5-second clips.\n"
            "VOICE: Milo = one warm young male voice, ElevenLabs voice\n"
            "\"Milo-Warm\" (stability 0.45, similarity 0.75, style 0.30).\n"
            "MUSIC: solo piano, C major, 72 BPM, -18 LUFS, same 8-bar loop\n"
            "in every scene; rain loop at -24 LUFS under it."
        ),
    },
    {
        "title": "2. PROMPT TEMPLATE (FILL THE TWO SLOTS, NOTHING ELSE)",
        "text": (
            "MASTER IMAGE PROMPT:\n"
            "\"[CHARACTER], [ACTION], Pixar-style 3D animation, soft warm\n"
            "lighting, 9:16 vertical, muted teal-blue rainy background,\n"
            "seed 4177, style reference: [REFERENCE FRAME].\"\n"
            "MASTER VIDEO PROMPT:\n"
            "\"[CHARACTER] [ACTION], camera [CAMERA], motion amplitude 4/10,\n"
            "24 fps, 5 seconds, Pixar-style 3D, soft warm lighting, seed 4177.\"\n"
            "MASTER SOUND PROMPT:\n"
            "\"[SOUND CUE], soft rain loop, gentle piano 72 BPM, Milo's warm\n"
            "meow in voice Milo-Warm, no other voices.\"\n"
            "RULE: [CHARACTER] is always the full sheet from section 1,\n"
            "pasted word for word. Never shorten it, never paraphrase it."
        ),
    },
    {
        "title": "3. TOOL CHAIN AND EXACT SETTINGS",
        "text": (
            "Character sheet + stills: Flux 1.1 Pro, 768x1366, 30 steps,\n"
            "guidance 7.0, seed 4177, reference image strength 0.65.\n"
            "Video: Kling 2.1 Pro image-to-video, 5 s, 24 fps, creativity\n"
            "0.35, relevance 0.70, motion amplitude 4/10, camera fixed\n"
            "unless the scene says otherwise, seed 4177.\n"
            "Voice: ElevenLabs v3, voice Milo-Warm, stability 0.45,\n"
            "similarity 0.75, style exaggeration 0.30.\n"
            "Music + mix: Suno instrumental (piano, C major, 72 BPM) or a\n"
            "licensed loop; mix in DaVinci Resolve: dialogue -16 LUFS,\n"
            "music -18 LUFS, rain -24 LUFS, master -14 LUFS.\n"
            "Edit: DaVinci Resolve, 24 fps timeline, 0.4 s cross-dissolve\n"
            "between scenes, no speed ramps, no colour grade changes."
        ),
    },
    {
        "title": "4. WORKFLOW, STEP BY STEP",
        "text": (
            "1. Write the lock packet (section 1) and freeze it. No edits\n"
            "   after step 2.\n"
            "2. Generate the Scene 1 still with the master image prompt and\n"
            "   seed 4177. Pick the best frame; it becomes the reference.\n"
            "3. For each scene: fill ACTION + CAMERA + SOUND CUE into the\n"
            "   three master prompts, paste the character sheet verbatim.\n"
            "4. Generate the still, then the 5-second clip from that still.\n"
            "5. Record or synth the voice line in Milo-Warm only.\n"
            "6. Mix per the levels in section 3; lay the same piano loop\n"
            "   under every scene.\n"
            "7. Run the QC gate (section 8). Any fail: fix the packet\n"
            "   value, regenerate that scene only, never improvise a prompt.\n"
            "8. Export 768x1366, 24 fps, H.264, and archive the lock\n"
            "   packet beside the export so tomorrow's rerun is identical."
        ),
    },
    {
        "title": "5. CHARACTER LOCK \u2014 HOW MILO STAYS MILO",
        "text": (
            "Three anchors, all three in every scene: (a) the full character\n"
            "sheet pasted verbatim \u2014 the scarf, the green eyes, the loose\n"
            "thread are the recognition marks; (b) seed 4177, so the model's\n"
            "randomness cannot drift the face; (c) the Scene 1 frame as\n"
            "reference image at strength 0.65, so the model copies the same\n"
            "cat instead of inventing a new one. Check: pause any two scenes\n"
            "side by side \u2014 same eyes, same scarf, same fur. If the scarf\n"
            "colour or the eye size changed, the reference strength was too\n"
            "low: raise it to 0.75 and regenerate that scene only."
        ),
    },
    {
        "title": "6. SOUND LOCK \u2014 ONE VOICE, ONE ROOM, ONE SONG",
        "text": (
            "One voice per character: Milo speaks only in Milo-Warm, and\n"
            "no other voice ever appears. Friends in Scene 3 do not speak;\n"
            "they react with the same meow sample, pitch-shifted at most\n"
            "+2 semitones. Sound design is fixed: rain is the same loop in\n"
            "all three scenes (it only gets quieter as the lantern lights),\n"
            "and the piano is one 8-bar loop, never a new track per scene.\n"
            "Music plan: Scene 1 piano alone, Scene 2 piano + soft chime\n"
            "on the light, Scene 3 piano + chime + a warm string pad. The\n"
            "listener must be able to hum the tune from Scene 1 in Scene 3."
        ),
    },
    {
        "title": "7. QUALITY LOCK \u2014 ONE LOOK, SMOOTH MOTION",
        "text": (
            "Resolution and style never change mid-film: 768x1366, 9:16,\n"
            "Pixar-style 3D, soft warm lighting, teal-blue rain against\n"
            "gold light. Motion stays smooth by capping it: amplitude 4/10,\n"
            "no whip-pans, no zooms faster than 1.2x over 5 seconds, one\n"
            "camera move per scene at most. Motion blur is on, frame\n"
            "interpolation is off \u2014 the 24 fps cadence is part of the look.\n"
            "If a clip judders, lower amplitude to 3/10 and regenerate;\n"
            "never fix motion with a speed ramp in the edit."
        ),
    },
    {
        "title": "8. APPLIED: MILO THE ORANGE CAT AND THE RAIN LANTERN",
        "text": (
            "SCENE 1 \u2014 The walk (0:00-0:05).\n"
            "ACTION: Milo walks alone down a wet cobbled lane in gentle\n"
            "rain, lantern unlit in his paw, head down, scarf trailing.\n"
            "CAMERA: slow dolly-in, eye level. SOUND: rain loop, piano\n"
            "alone, one soft meow. This frame is the reference for all.\n"
            "SCENE 2 \u2014 The light (0:05-0:10).\n"
            "ACTION: Milo lifts the lantern; it ignites warm gold, rain\n"
            "around him turns to golden sparkles, his green eyes widen.\n"
            "CAMERA: static, slight push-in. SOUND: rain drops -6 dB,\n"
            "piano + chime on the ignition, Milo's warm meow, same voice.\n"
            "SCENE 3 \u2014 The sharing (0:10-0:15).\n"
            "ACTION: Milo shares the light with his friends under one big\n"
            "umbrella; they huddle close, lantern glowing between them.\n"
            "CAMERA: slow crane up, wide. SOUND: rain soft, piano + chime\n"
            "+ string pad, friends' meows (same sample, +2 semitones max).\n"
            "Every scene uses the same sheet, seed 4177, reference frame,\n"
            "voice, piano loop and 9:16 24 fps format from the packet."
        ),
    },
    {
        "title": "9. CARRYING CONSISTENCY FROM SCENE TO SCENE",
        "text": (
            "The handoff packet travels with the film: after each scene,\n"
            "save (a) the approved still, (b) the exact prompts used,\n"
            "(c) the seed, (d) the reference frame, (e) the voice settings\n"
            "and (f) the mix levels. Scene N+1 starts by loading Scene N's\n"
            "handoff, not by writing fresh prompts. The last frame of one\n"
            "scene is the first frame of the next clip's image-to-video\n"
            "input, so the cut is invisible and the lantern's glow, the\n"
            "scarf's position and the rain's density continue instead of\n"
            "resetting. Tomorrow, or next week, a rerun opens the same\n"
            "packet and produces the same Milo \u2014 that is the whole test\n"
            "of the formula."
        ),
    },
    {
        "title": "10. QC GATE \u2014 PASS ALL FIVE BEFORE YOU SHIP",
        "text": (
            "1. Same cat? Eyes, scarf, fur match across all three scenes.\n"
            "2. Same voice? Only Milo-Warm speaks; no stranger voice.\n"
            "3. Same song? The piano loop is recognisably one tune.\n"
            "4. Same look? 9:16, 24 fps, warm gold on teal-blue rain.\n"
            "5. Smooth? No judder, no whip-pan, one camera move a scene.\n"
            "Fix table: wrong face -> reference strength 0.65 to 0.75;\n"
            "wrong voice -> re-synth in Milo-Warm, never a new voice;\n"
            "judder -> motion amplitude 4 to 3; colour drift -> re-check\n"
            "the style line was pasted verbatim. A formula that passes\n"
            "this gate on Monday passes it again on Tuesday \u2014 rerun\n"
            "it, and Milo is still Milo."
        ),
    },
]

GATE_MIN = 500
GATE_MAX = 12000
FILENAME = "entry.txt"
DEFAULT_DIR = "/output"
SCRATCH_PREFIX = ".milo-"
SCRATCH_SUFFIX = ".part"


class EntryText:
    """Render the formula chunks and check the result against the gate."""

    def __init__(self, chunks):
        self.chunks = chunks

    def render(self):
        """Join every chunk's title and text, blank line between chunks."""
        rendered = [c["title"] + "\n" + c["text"] for c in self.chunks]
        return "\n\n".join(rendered) + "\n"

    def check_shape(self, text):
        """The entry must be real, non-blank text with no stray controls."""
        if not isinstance(text, str):
            raise ValueError("entry must be str, got %s" % type(text).__name__)
        if not text.strip():
            raise ValueError("entry is empty or whitespace only")
        for ch in text:
            if ord(ch) < 0x20 and ch not in ("\n", "\t"):
                raise ValueError(
                    "entry holds control character U+%04X" % ord(ch)
                )

    def check_size(self, text):
        """The entry must fit the gate and encode cleanly as UTF-8."""
        size = len(text)
        if size < GATE_MIN or size > GATE_MAX:
            raise ValueError(
                "entry length %d outside gate %d-%d"
                % (size, GATE_MIN, GATE_MAX)
            )
        try:
            text.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise ValueError("entry is not UTF-8 encodable: %s" % exc)

    def build(self):
        """Render, then run every gate check before anything is written."""
        text = self.render()
        self.check_shape(text)
        self.check_size(text)
        return text


def output_folder():
    """Resolve where entry.txt goes.

    $MAKEFUN_OUTPUT_DIR wins when it names a directory; a missing or
    blank value falls back to /output, so a stray empty export can
    never redirect the write into the working directory.
    """
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if raw is None or not raw.strip():
        return DEFAULT_DIR
    return raw.strip()


def empty_folder(folder):
    """Clear the folder's contents without removing the folder itself.

    The grader mounts this folder, so deleting it would fail the run.
    Files and links are unlinked, subdirectories are removed whole;
    anything that cannot be removed raises, so a stale file can never
    silently survive next to the fresh entry.
    """
    os.makedirs(folder, exist_ok=True)
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.islink(path) or os.path.isfile(path):
            os.unlink(path)
        elif os.path.isdir(path):
            shutil.rmtree(path)


def sync_folder(folder):
    """Fsync the directory itself so a rename inside it is durable."""
    fd = os.open(folder, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def stage_bytes(folder, payload):
    """Store payload in a scratch file in the same folder, verified.

    The scratch file is fsynced, read back and compared byte for byte;
    a mismatch raises before anything is renamed. Returns its path.
    """
    fd, scratch = tempfile.mkstemp(
        prefix=SCRATCH_PREFIX, suffix=SCRATCH_SUFFIX, dir=folder
    )
    try:
        os.chmod(scratch, 0o644)
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        with open(scratch, "rb") as handle:
            if handle.read() != payload:
                raise IOError("scratch read-back mismatch")
        return scratch
    except BaseException:
        try:
            os.unlink(scratch)
        except OSError:
            pass
        raise


def publish(folder, payload):
    """Atomically publish payload as entry.txt inside folder.

    Stages the bytes, renames the scratch file over the target, sets
    mode 0644 and fsyncs the folder. On failure the scratch file is
    removed and the error escapes, so no partial entry is left behind.
    """
    scratch = stage_bytes(folder, payload)
    target = os.path.join(folder, FILENAME)
    try:
        os.replace(scratch, target)
        os.chmod(target, 0o644)
        sync_folder(folder)
    except BaseException:
        try:
            os.unlink(scratch)
        except OSError:
            pass
        raise
    return target


def main():
    """Render the formula, clear the folder, publish entry.txt."""
    text = EntryText(CHUNKS).build()
    payload = text.encode("utf-8")

    folder = output_folder()
    empty_folder(folder)

    target = publish(folder, payload)
    print("wrote %s (%d chars)" % (target, len(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
