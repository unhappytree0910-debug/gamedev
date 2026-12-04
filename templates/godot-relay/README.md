# Signal Relay

Godot의 짧은 2D 반응 게임입니다. **Start relay**를 누르면 15초 동안 불이 켜진 패드를 다섯 번 맞힙니다. 키보드 `1`·`2`·`3` 또는 터치로 조작합니다. 타이머가 끝나거나 다른 패드를 눌렀다면 **Try again**으로 재시작합니다.

```sh
engine=$(python3 tools/install-godot.py)
"$engine" --path .
bash tools/build-web.sh
```

`main.tscn`은 화면과 타이머를 배치하고 `relay.gd`는 입력·진행·결과를 처리합니다. Web에서는 `build/web/`을 HTTP로 서빙하고 시작, 입력, 완료와 재시작을 확인합니다.
