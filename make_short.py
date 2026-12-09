"""한 번에 숏츠 만들기 / Make a short in one command

사용법 (Usage):
    python3 make_short.py examples/demo_spec.json --video my_video.mp4 --out my_short.mp4

하는 일 (What it does):
  1. 대본(spec)의 시간을 영상 파일 기준으로 맞춤      -> build/config.json
  2. 필요한 구간만 잘라서 하나로 붙임 (메모리 절약)     -> build/cut/
  3. 세로 숏츠로 렌더링 (제목·자막·단어 카드·엔딩)     -> --out
  4. 검증: 자막이 뜨는 순간마다 실제 말소리가 있는지,
     영상·소리 길이가 같은지 확인                    -> 결과를 화면에 출력
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "tools")


def build_config(spec, video, offset):
    """spec 시간(원본 영상 기준) -> 녹화 파일 기준 시간으로 바꾸기"""
    r = lambda x: round(x - offset, 3)
    c = {k: v for k, v in spec.items() if k not in ("seg", "subs", "terms", "offset")}
    c.update({"src": video, "endcard": spec.get("endcard", 3.5),
              "vf": spec.get("vf", "crop=1080:608:0:0,"),
              "vid_y": spec.get("vid_y", 400), "vid_h": spec.get("vid_h", 608)})
    c["segments"] = [[r(a), r(b)] for a, b in spec["seg"]]
    c["subs"] = [{"s": r(a), "e": r(b), "en": en, "ko": ko} for a, b, en, ko in spec["subs"]]
    c["terms"] = [{"t": r(t), "en": e, "pr": p, "ko": k, "ex": x} for t, e, p, k, x in spec["terms"]]
    # 모든 자막·단어 카드가 사용하는 구간 안에 있는지 확인
    for s in c["subs"] + [{"s": t["t"], "e": t["t"]} for t in c["terms"]]:
        if not any(a - 0.05 <= s["s"] and s["e"] <= b + 0.3 for a, b in c["segments"]):
            sys.exit(f"구간 밖에 있는 자막/카드가 있어요: {s}")
    return c


def run(cmd):
    print("$", " ".join(cmd)); subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("--video", required=True)
    ap.add_argument("--out", default="short.mp4")
    ap.add_argument("--offset", type=float, default=None,
                    help="녹화 파일 0초가 원본의 몇 초인지 (spec의 offset보다 우선)")
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    offset = a.offset if a.offset is not None else spec.get("offset", 0)
    os.makedirs("build", exist_ok=True)
    cfg_path = "build/config.json"
    json.dump(build_config(spec, a.video, offset), open(cfg_path, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    run([sys.executable, os.path.join(TOOLS, "compact.py"), cfg_path])
    run([sys.executable, os.path.join(TOOLS, "render.py"), cfg_path, a.out])
    run([sys.executable, os.path.join(TOOLS, "verify.py"), cfg_path, a.out])


if __name__ == "__main__":
    main()
