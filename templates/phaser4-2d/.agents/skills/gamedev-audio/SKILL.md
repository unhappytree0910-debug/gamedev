---
name: gamedev-audio
description: Implement and verify game audio, mute settings, and playback across game states.
---

1. Assign music, ambience and effects to the project's mixer channels. Reuse audio assets and preserve source credits.
2. Start browser audio after the first allowed user interaction. Apply stored mute and volume preferences before playback.
3. Check transitions through pause, restart, scene change and app resume. Confirm repeated events do not stack unwanted voices and critical information has a visual equivalent.

## 에셋 반입 전 정량 검사

NumPy와 SoundFile이 설치된 환경에서 에셋별로 검증한다. `--loop`는 실제 반복 재생하는 클립에 지정한다.

```sh
python core/validators/validate_audio.py hit.wav --category sfx --json-out hit.qa.json
python core/validators/validate_audio.py loop.ogg --category bgm --loop --json-out loop.qa.json
```

- SFX는 어느 한 채널이 −40 dBFS에 15 ms 안에 도달해야 한다. `--fix-trim`은 이 기준을 넘기는 SFX의 앞부분을 최초 도달 샘플까지 파일에서 직접 잘라낸다. 트림한 파일을 다시 읽어 측정한다.
- 피크가 −1 dBFS를 초과하거나 같은 채널에 연속된 풀스케일 샘플이 있으면 실패한다. 통합 RMS 허용 범위는 SFX −28~−6 dBFS, BGM −32~−10 dBFS다.
- 루프는 각 채널의 마지막 샘플과 첫 샘플 사이의 절대 진폭 차가 0.02 이하여야 한다. 통과 시 종료 코드 0, 실패 시 1이다. `--json-out`을 생략하면 표준 출력에 JSON을 기록한다.
