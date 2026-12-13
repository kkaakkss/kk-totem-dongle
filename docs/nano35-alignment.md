# Nano35 기준 TOTEM 키맵 통일 — 2026-12-13

기준: kkaakkss/zmk-charybdis-nano-dongle `f8b0dfd`.
이 문서의 공통 위치 번호는 Nano35의 0–34다. TOTEM 펌웨어 번호와 구분한다.

## 범위

- 공통 35키 × 기본 4레이어 중 136개 바인딩을 Nano와 맞췄다.
- 사용자의 선택대로 OSL 16–19의 OLED 타이머는 이식하지 않았다.
  이 네 자리는 TOTEM의 기존 transparent를 유지한다.
- TOTEM 고유 3키(원래 인덱스 20/31/37)는 각 레이어의 기존 기능을 보존한다.
- 트랙볼 모드·Mouse 진입 콤보·Nano의 OLED 코드는 이식하지 않는다.
- 보드, 전원, BLE, Studio 및 빌드 대상 설정은 기존 TOTEM 저장소대로 유지한다.

## 주요 변경

| 항목 | 통일 후 |
|---|---|
| BASE 19 | 탭 `;` / 홀드 `:` |
| BASE 33 / 34 | Right Alt / Space·Shift |
| NAV·NUM | Nano와 같은 공통 위치 배치 |
| OSL 1/2/20/21/22/23 | F13/F14/F15/F16/F17/Win+Tab |
| BASE 11+13 | NUM: 홀드 / 두 번 눌러 고정 |
| NUM 11+13 | BASE 복귀 |
| BASE 11+23 | C |
| BASE 17+26 / 18+27 | `!` / `?` |
| OSL 0+9 | Studio unlock |

47개 공통 키보드 콤보를 위치 환산해 적용했다. 기존 TOTEM에서 같은 위치에
C와 NUM이 중복되던 등록을 해소했다. HRM 및 탭댄스 시간 설정은 Nano와 같다.

## 검증 및 설치

로컬 빌드: **seeeduino_xiao_ble / totem_dongle / Studio USB snippet** 성공.
생성 DTS의 4×38 키, 콤보 위치, Studio/central 설정과 UF2 보드 계열·주소를 검사했다.
실제 키 입력, HRM 감각, 좌우 BLE 및 Studio 재연결은 실기기 확인 대기다.

현재 GitHub build.yaml과 같은 **XIAO BLE 동글용**이다. nice!nano 동글에 사용하지 않는다.
일반 키맵 변경이므로 현재 구성에서는 동글만 갱신하며 좌우·settings reset은 불필요하다.
Studio에서 런타임 키맵을 수정해 저장한 적이 있다면 새 펌웨어의 기본 키맵이 가려질 수 있다.
그 경우 Studio에서 먼저 새 배치 적용 상태를 확인한다.

비교 검사:

```powershell
python scripts/verify-nano-alignment.py --nano-keymap <Nano 저장소의 config/nano35.keymap>
```

`--workspace <west workspace> --build-dir <build directory>`를 추가하면 생성 DTS/Kconfig/UF2도 검사한다.
