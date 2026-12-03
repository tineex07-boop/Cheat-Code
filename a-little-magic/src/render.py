"""Parallel renderer: python3 src/render.py [workers] [start_s end_s]
Renders frames with scenes.frame(t) in N processes, each encoding an H.264 segment, then concatenates."""
import os, sys, subprocess, json, time
from multiprocessing import Process
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
def work(k, f0, f1, out):
    sys.path.insert(0, os.path.dirname(__file__))
    from scenes import frame
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "2", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(f0, f1):
        p.stdin.write(frame(i / FPS).tobytes())
        if (i - f0) % 300 == 0: print(f"[w{k}] {i - f0}/{f1 - f0} {time.time() - t0:.0f}s", flush=True)
    p.stdin.close(); p.wait(); print(f"[w{k}] done", flush=True)
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    T = json.load(open(f"{ROOT}/render/timeline.json"))
    a = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0; b = float(sys.argv[3]) if len(sys.argv) > 3 else T['total']
    F0, F1 = int(a * FPS), int(b * FPS); seg = f"{ROOT}/render/segments"; os.makedirs(seg, exist_ok=True)
    cuts = [F0 + (F1 - F0) * k // n for k in range(n + 1)]
    ps = [Process(target=work, args=(k, cuts[k], cuts[k + 1], f"{seg}/seg{k:02d}.mp4")) for k in range(n)]
    [p.start() for p in ps]; [p.join() for p in ps]
    open(f"{seg}/list.txt", "w").write("".join(f"file 'seg{k:02d}.mp4'\n" for k in range(n)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{seg}/list.txt", "-c", "copy", f"{ROOT}/render/video_only.mp4"], check=True)
    print("video ok")
