"""tools/new_project.py — create a project folder for one video.

  python tools/new_project.py --name my-video --voice "C:/path/voiceover.mp3" [--script path] \
      --aspect 16:9|9:16 --resolution 720p|1080p|1440p|2160p [--style emerald] [--fps 24] [--captions]
      [--preset character-sheet]   copy a saved series style (presets/<name>: config defaults + cast, sets, example shots)
      [--duration 60]              instead of --voice, to sketch shots before the voiceover exists
"""
import argparse, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import probe_duration, save_json

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--voice")
ap.add_argument("--duration", type=float)
ap.add_argument("--preset")
ap.add_argument("--script")
ap.add_argument("--aspect", default="16:9", choices=["16:9", "9:16"])
ap.add_argument("--resolution", default="1080p", choices=["720p", "1080p", "1440p", "2160p", "4k"])
ap.add_argument("--style", default="emerald")
ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--title", default="")
ap.add_argument("--captions", action="store_true", help="burn word-by-word captions (recommended for 9:16)")
a = ap.parse_args()
if not a.voice and not a.duration: ap.error("give --voice (or --duration to sketch without a voiceover)")

root = os.path.join("projects", a.name)
for d in ["input", "timeline", "story", "scenes/sets", "scenes/shots", "build", "out", "audio"]:
    os.makedirs(os.path.join(root, d), exist_ok=True)
voice_dst = None
if a.voice:
    voice_dst = os.path.join("input", "voiceover" + os.path.splitext(a.voice)[1].lower())
    shutil.copy2(a.voice, os.path.join(root, voice_dst))
script_dst = None
if a.script:
    script_dst = os.path.join("input", "script" + os.path.splitext(a.script)[1].lower())
    shutil.copy2(a.script, os.path.join(root, script_dst))
dur = probe_duration(os.path.join(root, voice_dst)) if voice_dst else a.duration
cfg = {"title": a.title or a.name, "aspect": a.aspect, "resolution": a.resolution, "fps": a.fps, "style": a.style,
       "voiceover": voice_dst.replace("\\", "/") if voice_dst else None, "script": script_dst.replace("\\", "/") if script_dst else None,
       "duration": round(dur, 3), "captions": bool(a.captions), "bars": None, "fadeIn": 0.5, "fadeOut": 0.8,
       "music": {"enabled": True, "gainDb": -17}, "sfx": {"enabled": True, "gainDb": -6}, "loudness": -14}
if a.preset:
    pdir = os.path.join("presets", a.preset)
    if not os.path.isdir(pdir): sys.exit(f"no preset {pdir}")
    over = json.load(open(os.path.join(pdir, "preset.json"), encoding="utf-8"))
    explicit = {k for k in ("aspect", "resolution", "style") if any(x.startswith("--" + k) for x in sys.argv)}
    cfg.update({k: v for k, v in over.items() if k not in explicit})
    if a.captions: cfg["captions"] = True
    shutil.copytree(os.path.join(pdir, "scenes"), os.path.join(root, "scenes"), dirs_exist_ok=True)
    if not os.path.exists(os.path.join(root, "story", "shots.json")):
        save_json(os.path.join(root, "story", "shots.json"), {"title": cfg["title"], "duration": cfg["duration"], "shots": [], "music": [], "sfx": []})
save_json(os.path.join(root, "config.json"), cfg)
print(f"created {root}  ({'voiceover' if voice_dst else 'sketch'} {dur:.1f}s, {cfg['aspect']} {cfg['resolution']} @ {a.fps}fps, style {cfg['style']}" + (f", preset {a.preset})" if a.preset else ")"))
