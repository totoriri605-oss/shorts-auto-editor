"""데모용 가로 영상 만들기 (말소리 대신 '삐' 소리가 들어가요)
Make a 16:9 demo video. Beeps stand in for speech so the verifier has something to hear.
사용법: python3 examples/make_demo_video.py  ->  demo_video.mp4"""
import subprocess
# 말하는 구간(초) / "speech" windows
speech = [(1.2, 4.8), (5.2, 8.8), (12.2, 15.8), (16.2, 19.8)]
vol = "+".join(f"between(t,{a},{b})" for a, b in speech)
subprocess.run(["ffmpeg", "-y", "-v", "error",
    "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30:duration=21",
    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=21",
    "-filter_complex", f"[1:a]volume='0.6*({vol})':eval=frame[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
    "-c:a", "aac", "-shortest", "demo_video.mp4"], check=True)
print("ok demo_video.mp4")
