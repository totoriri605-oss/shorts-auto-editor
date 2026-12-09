# 🎬 shorts-auto-editor

**가로 영상 하나 + 자막 대본 하나 → 세로 숏츠(1080×1920) 완성 + 자막 싱크 자동 검사**

영어 인터뷰·강연·내 영상을 **한글 자막 + 영어 원문 + "오늘의 영어 단어" 카드**가 들어간 숏츠로 만들어 주는 파이썬 도구예요.
만들고 나면 **자막이 뜨는 순간마다 진짜 말소리가 나는지** 기계가 검사해 줘요. 자막이 밀렸으면 바로 알려줘요.

> English: Turn one landscape video + a timed subtitle script into a vertical 1080×1920 short with
> Korean/English subtitles, vocabulary cards and an end card — then automatically verify that every
> subtitle lands on actual speech.

![예시 화면](docs/preview.jpg)

---

## ✨ 이런 걸 해줘요

| 단계 | 하는 일 |
|---|---|
| 1. 구간 자르기 | 대본에 적은 구간만 잘라서 이어 붙여요 (긴 영상도 메모리 걱정 없이) |
| 2. 화면 구성 | 상단 태그 · 2줄 제목 · 부제 · 가운데 영상 · 영어+한글 자막 · 단어 카드 · 출처 |
| 3. 엔딩 카드 | 오늘 배운 단어 모아보기 + 댓글 유도 문구 (3.5초) |
| 4. **자동 검증** | 자막 시작 시점의 음량을 재서 "조용한데 자막이 떠 있으면" 경고 + 영상/소리 길이 비교 |

---

## 🛠 설치 (처음 한 번만)

1. **Python 3.9+** 설치
2. **ffmpeg** 설치
   - Mac: `brew install ffmpeg`
   - Windows: `winget install ffmpeg`
   - Linux: `sudo apt install ffmpeg`
3. **Noto Sans CJK 폰트** 설치 (한글용)
   - Mac: `brew install --cask font-noto-sans-cjk`
   - Linux: `sudo apt install fonts-noto-cjk-extra`
   - Windows: [Google Fonts](https://github.com/notofonts/noto-cjk/releases)에서 `NotoSansCJK-*.ttc` 받아서 설치
   - 폰트를 다른 폴더에 두었다면: `export SHORTS_FONT_DIR=/폰트/폴더/`
4. 파이썬 패키지 설치
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 1분 데모

```bash
python3 examples/make_demo_video.py          # 데모용 영상 생성 (말소리 대신 '삐' 소리)
python3 make_short.py examples/demo_spec.json --video demo_video.mp4 --out demo_short.mp4
```

끝나면 `demo_short.mp4`가 생기고, 화면에 이런 검사 결과가 나와요:

```
  0.20  -25.9 갖고 있는 짧은 영상 하나로 시작하세요
  4.20  -25.8 들리는 시간에 맞춰 자막을 한 번만 적으면 돼요
  ...
어긋난 자막 수 (BAD): 0      ← 0이면 통과!
```

## 📝 내 영상으로 만들기

1. `examples/demo_spec.json`을 복사해서 내용을 바꿔요 (아래 형식 참고)
2. 실행:
   ```bash
   python3 make_short.py my_spec.json --video my_video.mp4 --out my_short.mp4
   ```

### 대본(spec) 형식

```jsonc
{
  "tag": "상단 보라색 태그",
  "title": ["제목 첫 줄", "제목 둘째 줄"],
  "subtitle": "제목 아래 작은 글씨",
  "credit": "원본: 출처 표기",
  "next": "엔딩 카드 맨 아래 문구 (댓글 유도)",
  "label": "IT 영어",            // (선택) 단어 카드 이름: "오늘의 IT 영어"
  "offset": 0,                    // (선택) 영상 파일 0초가 원본 시간으로 몇 초인지
  "seg":   [[시작, 끝], ...],     // 쓸 구간들 (초)
  "subs":  [[시작, 끝, "English", "한글 자막\n두 줄도 가능"], ...],
  "terms": [[나오는 시간, "Word", "발음", "뜻", "예문 = 해석"], ...]
}
```

- 모든 시간은 **원본 영상 기준 초**로 적으면 돼요. 잘라 붙인 뒤 시간은 도구가 알아서 계산해요.
- 자막·단어 카드가 `seg` 구간 밖에 있으면 실행 전에 알려줘요.
- 입력 영상은 **가로(16:9)** 기준이에요. 다른 비율이면 spec에 `"vf"`, `"vid_y"`, `"vid_h"`로 조정해요.

### 자막 시간은 어떻게 얻나요?

- 내 영상이면: Whisper 같은 음성 인식으로 **단어별 시간**을 뽑으면 가장 정확해요.
- 유튜브 자동 자막을 참고할 수도 있지만, 남의 영상을 쓸 때는 아래 **저작권 주의**를 꼭 읽어 주세요.

---

## 📁 폴더 구조

```
shorts-auto-editor/
├── make_short.py          # 한 번에 실행 (대본 → 설정 → 자르기 → 렌더 → 검증)
├── tools/
│   ├── compact.py         # 필요한 구간만 잘라 붙이고 시간 다시 계산
│   ├── render.py          # 세로 숏츠 렌더링 (Pillow + ffmpeg)
│   └── verify.py          # 자막 ↔ 말소리 싱크 검사
├── examples/
│   ├── demo_spec.json     # 대본 예시
│   └── make_demo_video.py # 데모 영상 생성기
└── docs/preview.jpg
```

## ⚠️ 저작권 주의 (꼭 읽어주세요)

이 도구는 **편집만** 해요. 영상을 내려받거나 녹화하는 기능은 없어요.
- **내가 찍은 영상**, 또는 **사용 허락을 받은 영상**에 쓰는 걸 권장해요.
- 다른 사람의 영상을 잘라 쓰면 저작권 문제가 생길 수 있고, 유튜브 정책(재사용 콘텐츠 등)에 따라 수익 창출이 제한될 수 있어요.
- 출처 표기(`credit`)를 넣어도 허락을 받은 걸로 치지 않아요.

## 💡 이렇게도 써보세요

- 매장·시술·제품 영상 → **영어/일본어/중국어 자막 숏츠** (외국인 손님 대상 홍보)
- 내 강의·발표 영상 → 핵심 1분 + 용어 카드
- 언어 공부 채널 → "오늘의 단어" 시리즈

## License

MIT
