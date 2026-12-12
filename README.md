# Cinema — AI 시네마틱 영상 제작 파이프라인

> **공개 저장소 안내:** 개인 제작물과 예제 프로젝트는 포함하지 않습니다. `projects/`는 비어 있으며, `projects/signal_zero/` 아래의 영상·이미지·스토리·설정·프롬프트와 `previs-studio/public/beats.json`은 별도로 준비해야 합니다. 아래에서 SIGNAL ZERO를 참조하는 명령과 파일은 해당 자료를 개인적으로 보유하고 복사한 경우의 예시입니다. `PRD.md`, `GLOSSARY.md`, `EXP.md`, `docs/`, `.agents/skills/`도 공개본에는 포함되지 않습니다.

스토리와 카메라 계획, 이미지 레퍼런스를 준비해 AI 영상 생성에 전달하는 프로젝트입니다. 첫 번째 예제 **《SIGNAL ZERO》**는 45초짜리 SF 심리 스릴러이며, 17개 장면의 스토리보드와 이미지, Blender 블로킹, 웹 프리비즈, HappyWan 프롬프트를 포함합니다.

이 문서는 **다른 컴퓨터에 프로젝트를 옮겨 처음부터 실행하는 방법**을 설명합니다. 명령어는 macOS 터미널 기준입니다. Windows에서는 Blender와 웹 앱을 설치할 수 있지만, 아래 셸 명령과 경로는 그대로 동작한다고 검증되지 않았습니다. Windows에서 실행한다면 WSL/Linux 환경과 별도의 Blender 경로를 직접 확인해야 합니다.

## 목차

1. [전체 작업 흐름](#1-전체-작업-흐름)
2. [필요한 프로그램과 계정](#2-필요한-프로그램과-계정)
3. [프로젝트 복사](#3-프로젝트-복사)
4. [macOS 도구 설치](#4-macos-도구-설치)
5. [Python 환경 설치](#5-python-환경-설치)
6. [Previs Studio 설치와 실행](#6-previs-studio-설치와-실행)
7. [레퍼런스 이미지 준비](#7-레퍼런스-이미지-준비)
8. [Blender 블로킹 만들기](#8-blender-블로킹-만들기)
9. [HappyWan 입력 준비](#9-happywan-입력-준비)
10. [자동 시각 QA](#10-자동-시각-qa)
11. [새 작품으로 확장하기](#11-새-작품으로-확장하기)
12. [스킬과 AI 에이전트](#12-스킬과-ai-에이전트)
13. [문제 해결](#13-문제-해결)
14. [주요 파일](#14-주요-파일)

## 1. 전체 작업 흐름

```text
이야기와 스토리보드
    ↓
Master Sheet: 인물·배경·소품 기준 이미지
    ↓ 자동 크롭
Reference Chip: 장면별 개별 참고 이미지
    ↓
Blender: 단순한 인물 모형과 카메라 동선으로 블로킹 영상 제작
    ↓
Previs Studio: 웹에서 시간·구도·조명 분위기 확인
    ↓
프롬프트 + 이미지 + 블로킹 영상을 HappyWan 입력으로 준비
```

- **Master Sheet**: 한 인물이나 배경을 여러 각도·상태로 모은 원본 이미지.
- **Reference Chip**: Master Sheet에서 한 칸씩 잘라낸 개별 이미지.
- **블로킹 영상**: 단순한 캡슐 인물과 공간으로 카메라·위치·타이밍을 리허설하는 영상. 최종 영화가 아닙니다.
- **Previs Studio**: 브라우저에서 3D 모형과 타임라인을 조작하는 미리보기 도구. 최종 생성 결과와 동일한 렌더러는 아닙니다.
- **One-Pass Block**: 프로젝트에서 45초 이하 장면을 한 번의 요청으로 생성하도록 구성한 단위.

개인 작업 공간에 포함되어 있다면 프로젝트 설계는 `PRD.md`, 용어는 `GLOSSARY.md`, 유튜브 설명 대본은 `EXP.md`를 참고하세요. 이 문서들은 공개 저장소에서 제외됩니다.

## 2. 필요한 프로그램과 계정

| 프로그램 | 필요한 경우 | 역할 | 설치 |
|---|---|---|---|
| macOS 터미널과 Bash | 공통 | 명령 실행 | macOS 기본 제공 |
| Python 3 | 이미지 슬라이싱·검증·QA | 파이썬 스크립트 실행 | [python.org](https://www.python.org/downloads/) 또는 Homebrew |
| Pillow | 이미지 슬라이싱 | Master Sheet를 PNG로 자르기 | Python 가상환경에 설치 |
| Node.js와 npm | 웹 프리비즈 | Vite와 Three.js 실행 | [nodejs.org](https://nodejs.org/en/download) |
| Blender | 블로킹을 새로 만들 때 | 3D 장면 및 카메라 렌더링 | [blender.org](https://www.blender.org/download/) |
| FFmpeg (`ffmpeg`, `ffprobe`) | 블로킹 MP4를 새로 만들 때 | 이미지 프레임을 MP4로 인코딩·확인 | [ffmpeg.org](https://ffmpeg.org/download.html) 또는 Homebrew |
| Playwright Python + Chromium | 자동 시각 QA를 실행할 때만 | 브라우저 자동 실행 및 스크린샷 | Python 가상환경에 설치 |
| Higgsfield 계정·CLI | HappyWan에 실제 요청을 보낼 때만 | 로그인, 파일 업로드, 생성 요청 | [Higgsfield CLI 안내](https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-access-higgsfield-via-cli) |
| Codex 등 AI 에이전트 | 스킬을 활용해 수정할 때만 | 프로젝트 스킬과 지침 활용 | 각 에이전트의 공식 설치 안내 참고 |

**최소 설치는 목적에 따라 다릅니다.** 이미 만들어진 MP4만 보려면 Blender는 필요하지 않습니다. 브라우저 프리비즈만 볼 때는 Node.js/npm과 브라우저가 필요하고, 새 블로킹 MP4를 만들려면 Blender와 FFmpeg가 추가로 필요합니다. 유료 생성 없이 준비 상태만 확인하는 dry-run에는 Higgsfield 로그인이나 CLI가 필요하지 않습니다.

이 저장소에는 OS별 완전한 버전 고정 파일이 없습니다. 현재 프로젝트 작업 환경에서 확인한 버전은 Python 3.9.6, Node.js 25.9.0, npm 11.12.1, Blender 5.2.3 LTS, FFmpeg 8.1입니다. 이는 **확인 당시의 환경 기록이지 모든 버전의 호환성 보증은 아닙니다.** Node 패키지 버전은 `previs-studio/package-lock.json`으로 관리합니다. Blender 5.0 이상은 macOS에서 Apple Silicon을 요구하므로 Intel Mac은 [Blender 공식 macOS 설치 안내](https://docs.blender.org/manual/en/dev/getting_started/installing/macos.html)에서 지원 버전을 확인하세요.

## 3. 프로젝트 복사

### 3-1. 옮겨야 할 것

새 컴퓨터에 프로젝트 폴더 전체를 복사합니다. 파일 공유, 외장 디스크 또는 접근 가능한 Git 저장소를 이용할 수 있습니다. 숨김 폴더인 `.agents`도 복사해야 프로젝트 로컬 스킬이 함께 옮겨집니다.

특히 다음이 빠지지 않았는지 확인하세요.

```text
cinema/
├── .agents/skills/                 # 선택: AI 에이전트용 프로젝트 스킬
├── docs/
├── pipeline/
├── previs-studio/
│   ├── package.json
│   ├── package-lock.json
│   ├── public/beats.json
│   └── src/
├── projects/signal_zero/
│   ├── assets/master_sheets/       # 원본 이미지
│   ├── assets/chips/               # 잘라낸 이미지
│   ├── assets/blocking/            # .blend와 MP4
│   ├── master_sheets.json
│   ├── beats.json
│   ├── storyboard.md
│   └── prompt_onepass.txt
├── scripts/
├── PRD.md
├── GLOSSARY.md
└── README.md
```

`previs-studio/node_modules/`와 `previs-studio/dist/`는 복사하지 않아도 됩니다. 새 컴퓨터에서 각각 설치·빌드합니다. 기존 `.venv/`도 컴퓨터 간에 복사하지 말고 새로 만드세요. 반면 이미지·`.blend`·MP4는 별도 백업하지 않으면 소실될 수 있으므로, 결과물을 그대로 이어 쓰려면 `projects/` 전체를 옮겨야 합니다.

Git을 쓴다면 `git clone <저장소-주소>` 후, 큰 바이너리 파일이나 Git LFS 파일 및 숨김 스킬이 실제로 내려왔는지 확인하세요. 현재 문서는 특정 Git 원격 저장소가 존재한다고 가정하지 않습니다. 로그인 토큰이나 계정 인증 정보는 프로젝트와 함께 복사하지 마세요.

### 3-2. 터미널에서 프로젝트 열기

Finder에서 프로젝트의 실제 위치를 확인한 뒤 터미널에서 이동합니다. 아래 경로는 예시입니다.

```bash
cd ~/Documents/cinema
pwd
ls
```

`README.md`, `PRD.md`, `scripts`, `projects`, `previs-studio`가 보이면 됩니다. **이 문서의 나머지 명령은 프로젝트 루트에서 시작한다고 가정합니다.** 다른 위치에 복사했다면 해당 경로로 이동하세요.

## 4. macOS 도구 설치

### 4-1. Homebrew

Homebrew는 macOS용 패키지 설치 도구입니다. 이미 설치했다면 건너뛰세요.

```bash
brew --version
```

명령을 찾을 수 없다면 [Homebrew 공식 설치 페이지](https://brew.sh/)의 현재 안내를 따르고, 설치 후 안내되는 PATH 설정도 완료하세요. 새 터미널을 열어 `brew --version`을 다시 확인합니다.

### 4-2. Python

[Python 공식 다운로드](https://www.python.org/downloads/)에서 macOS용 설치 파일을 사용하거나 Homebrew로 설치합니다.

```bash
brew install python
python3 --version
```

이미 `python3`가 있고 가상환경을 만들 수 있다면 다시 설치할 필요는 없습니다. 이 프로젝트의 Python 코드와 패키지가 호환되는지 아래 설치 단계에서 확인합니다.

### 4-3. Node.js와 npm

[Node.js 공식 다운로드](https://nodejs.org/en/download)에서 LTS 버전을 설치하거나 Homebrew를 사용합니다.

```bash
brew install node
node --version
npm --version
```

`node`와 `npm`이 모두 확인되어야 합니다. Vite 의존성이 Node 버전 오류를 내면 오류에 표시된 지원 범위를 확인하고 호환 버전을 설치하세요. 작업 머신에서 Node 25.9.0이 확인되었지만 모든 LTS 버전이 이 프로젝트에서 검증된 것은 아닙니다.

### 4-4. Blender

1. [Blender 공식 다운로드](https://www.blender.org/download/)에서 내 컴퓨터의 운영체제와 CPU에 맞는 파일을 받습니다.
2. macOS에서 다운로드한 `.dmg`를 열고 `Blender.app`을 `Applications` 폴더로 옮깁니다.
3. Finder에서 Blender를 한 번 열어 macOS의 실행 확인 절차를 마칩니다.
4. 터미널에서 다음 명령으로 설치 경로를 확인합니다.

```bash
/Applications/Blender.app/Contents/MacOS/Blender --version
```

응용 프로그램 이름이나 설치 위치가 다르면 위 경로와 아래 Blender 실행 명령을 실제 위치로 바꾸세요. 이 프로젝트 스크립트는 Blender 내부에 포함된 Python의 `bpy`를 사용합니다. 일반 시스템 Python에서 `python3 scripts/blender/build_blocking.py`로 실행하는 방식이 아닙니다.

### 4-5. FFmpeg

```bash
brew install ffmpeg
ffmpeg -version
ffprobe -version
```

두 버전이 표시되는지 확인하세요. MP4를 만드는 스크립트는 `ffmpeg`가 터미널의 `PATH`에서 검색되어야 합니다. 다른 방법으로 설치한다면 [FFmpeg 다운로드 안내](https://ffmpeg.org/download.html)를 참고하세요.

## 5. Python 환경 설치

프로젝트 루트에서 가상환경을 만들고 필요한 패키지를 설치합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install Pillow
```

`Pillow`는 이미지 슬라이싱에 필요합니다. 참고로 예산 검증 스크립트 자체는 Python 표준 라이브러리만 사용합니다. Playwright는 10번의 자동 QA를 할 때 추가로 설치합니다.

설치 확인:

```bash
python -c 'import PIL; print("Pillow", PIL.__version__)'
python3 scripts/validate_budget.py --project-dir projects/signal_zero
```

프로젝트 파일이 준비되어 있다면 검증 결과에 `STATUS : PASS`가 표시됩니다. 가상환경을 끝낼 때는 `deactivate`, 다시 사용할 때는 프로젝트 루트에서 `source .venv/bin/activate`를 실행하세요.

> 이 검증은 설정된 상한과 실제 PNG 개수를 확인합니다. `PASS`만으로 이미지의 내용, 참조 순서, 모든 예정 파일의 존재, 완성도를 보장하지 않습니다. 실제 이미지는 직접 열어서 확인하세요.

## 6. Previs Studio 설치와 실행

### 6-1. 의존성 설치

공개 저장소에는 타임라인이 포함되지 않습니다. 아래 경로에 자신의 호환 `beats.json`을 준비하세요. 개인 프로젝트 파일을 갖고 있다면 예를 들어 프로젝트 루트에서 다음과 같이 복사할 수 있습니다.

```bash
mkdir -p previs-studio/public
cp projects/signal_zero/beats.json previs-studio/public/beats.json
```

위 예시는 원본 파일이 별도로 준비된 경우에만 작동합니다. 개인 자료가 없다면 자체 타임라인 데이터가 필요하며, 이 저장소만으로는 예제 영상 전체를 재현할 수 없습니다. 프로젝트 루트에서 의존성을 설치합니다.

```bash
cd previs-studio
npm ci
```

`npm ci`는 `package-lock.json`에 기록된 의존성을 설치합니다. 인터넷 연결이 필요하며 새 컴퓨터에서 한 번 설치하면 됩니다.

### 6-2. 브라우저에서 보기

같은 `previs-studio` 폴더에서 실행합니다.

```bash
npm run dev
```

터미널에 표시되는 로컬 주소를 브라우저에서 엽니다. 기본 주소는 보통 `http://localhost:5173/`입니다. 5173 포트가 사용 중이면 Vite가 다른 포트를 안내할 수 있으므로 **터미널에 실제 표시된 주소**를 사용하세요. 실행 중에는 터미널을 열어두고, 종료할 때 `Control + C`를 누릅니다.

화면에서 재생·일시정지, 시간 슬라이더, 17개 비트 버튼, 감독 카메라와 자유 시점 전환을 사용할 수 있습니다.

### 6-3. 빌드 확인

```bash
npm run build
```

성공하면 `previs-studio/dist/`에 빌드 결과가 만들어집니다. 자동 QA는 `dist/`를 사용하므로 내용을 바꾼 뒤 다시 빌드해야 합니다.

```bash
cd ..
```

이제 다시 프로젝트 루트입니다.

### 6-4. 타임라인 파일 두 곳

현재 Blender가 읽는 파일은 `projects/signal_zero/beats.json`, 웹 앱이 읽는 파일은 `previs-studio/public/beats.json`입니다. 자동 동기화는 없습니다. 스토리나 카메라 데이터를 수정했다면 두 파일을 비교하고 의도적으로 동기화하세요.

```bash
cmp projects/signal_zero/beats.json previs-studio/public/beats.json
```

아무 출력 없이 종료 코드가 0이면 두 파일의 바이트가 동일합니다. 웹용 파일을 갱신한 후에는 웹 앱을 다시 빌드하고, Blender 영상을 새로 렌더링해야 기존 결과에도 변경이 반영됩니다. 덮어쓰기 전 변경 사항을 백업하세요.

## 7. 레퍼런스 이미지 준비

### 7-1. 어떤 파일을 사용하나?

- 구성과 파일명: `projects/signal_zero/master_sheets.json`
- 원본 이미지: `projects/signal_zero/assets/master_sheets/`
- 잘라낸 이미지: `projects/signal_zero/assets/chips/`

현재 예제는 인물 2명, 배경 2곳, 소품 4개와 총 28개의 칩을 계획합니다. 개별 시트의 그리드와 칩 이름은 JSON에 정의되어 있습니다. 실제 이미지를 생성하는 서비스·계정은 사용자가 별도로 선택해야 합니다. 이미지 생성 자체가 이 슬라이싱 스크립트에 포함되어 있지는 않습니다.

### 7-2. 시트에서 칩 만들기

Python 가상환경을 활성화한 뒤 프로젝트 루트에서 실행합니다.

```bash
python3 scripts/slice_sheets.py --project-dir projects/signal_zero
python3 scripts/validate_budget.py --project-dir projects/signal_zero
```

슬라이서는 **같은 이름의 칩 PNG를 덮어쓸 수 있습니다.** 수작업으로 수정한 칩이 있다면 먼저 백업하세요. 빠진 마스터 시트는 스킵될 수 있으므로 출력 메시지와 결과 이미지 수를 직접 확인하세요. `--generate-placeholders`는 원본이 없을 때 테스트용 이미지 생성을 위한 선택 옵션이며 최종 비주얼 자료를 대체하지 않습니다.

### 7-3. 이미지 인덱스 확인

HappyWan 프롬프트의 `@image1`, `@image2` 순서는 러너가 `find ... | sort`로 수집하는 파일 순서에 의존합니다. 새 칩을 추가·삭제하거나 파일명을 바꾼 뒤 반드시 프롬프트를 함께 수정하세요.

```bash
find projects/signal_zero/assets/chips -type f -name '*.png' | sort | nl -ba
```

출력된 번호와 `projects/signal_zero/prompt_onepass.txt`의 `ASSETS` 설명을 하나씩 대조합니다. 다른 OS나 로케일에서 정렬 순서가 달라질 수도 있으므로, **실제로 실행할 환경에서 출력된 순서**를 확인하세요.

## 8. Blender 블로킹 만들기

### 8-1. 기존 결과 먼저 보기

프로젝트에 파일이 복사되어 있다면 다음을 먼저 열어볼 수 있습니다.

```bash
open projects/signal_zero/assets/blocking/signal_zero_blocking_45s.mp4
open projects/signal_zero/assets/blocking/signal_zero_blocking.blend
```

MP4는 카메라 리허설 영상이고 `.blend`는 수정 가능한 Blender 프로젝트입니다.

SIGNAL ZERO의 개선된 캡슐 카메라 블로킹은 별도 버전으로 보관합니다.

```bash
open projects/signal_zero/blocking_v3/assets/blocking/signal_zero_blocking_45s.mp4
open projects/signal_zero/blocking_v3/assets/blocking/signal_zero_blocking.blend
```

V3는 기존 영상과 HappyWan 렌더를 덮어쓰지 않습니다. 관절과 얼굴이 없는 단일 캡슐 프록시와 별도 카메라 데이터를 사용한 구도 리허설이며, 인물 연기·대사·사운드까지 재현한 최종 영화는 아닙니다. 사람형으로 만들어진 V2는 이 프로젝트의 블로킹 규칙에 맞지 않으므로 사용하지 마세요. V3의 설정은 `projects/signal_zero/blocking_v3/beats.json`에 있으며 원본 `beats.json`이나 웹 프리비즈와 자동 동기화되지 않습니다. 또한 HappyWan 러너는 여전히 원본 블로킹 파일을 사용합니다.

V3를 다시 만들려면 프로젝트 루트에서 다음 명령을 실행합니다. V3 폴더의 `.blend`와 MP4는 덮어쓰므로 필요한 경우 미리 백업하세요.

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background \
  --python scripts/blender/build_blocking.py -- \
  --project-dir projects/signal_zero/blocking_v3
```

### 8-2. 새 `.blend`와 MP4 만들기

다음 명령은 `projects/signal_zero/beats.json`을 읽어 Blender 장면을 만들고, 1,080 프레임을 렌더링한 뒤 FFmpeg로 24fps MP4를 만듭니다. **기존 출력 `.blend`와 MP4를 덮어쓰므로 필요한 파일은 먼저 백업하세요.** 렌더링에는 시간이 걸리고 임시 프레임을 위한 디스크 공간도 필요합니다.

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background \
  --python scripts/blender/build_blocking.py -- \
  --project-dir projects/signal_zero
```

결과:

```text
projects/signal_zero/assets/blocking/signal_zero_blocking.blend
projects/signal_zero/assets/blocking/signal_zero_blocking_45s.mp4
```

장면 파일만 만들고 영상 렌더링을 생략하려면 `--skip-render`를 추가합니다. 이 경우 기존 `.blend`는 덮어쓸 수 있지만 MP4는 새로 만들어지지 않습니다.

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background \
  --python scripts/blender/build_blocking.py -- \
  --project-dir projects/signal_zero --skip-render
```

### 8-3. 출력 확인

```bash
ffprobe -v error -show_entries format=duration \
  -show_entries stream=codec_name,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 \
  projects/signal_zero/assets/blocking/signal_zero_blocking_45s.mp4
```

예제 목표는 1280×720, 24fps, 약 45초입니다. 메타데이터뿐 아니라 영상을 처음부터 끝까지 재생해 장면 전환, 카메라, 인물 위치를 직접 확인하세요. 렌더 중 실패하면 `assets/blocking/_frames/` 임시 폴더가 남을 수 있습니다. 원인을 확인한 뒤 필요한 경우 수동 정리하세요.

### 8-4. 카메라와 화면 검수 기준

- 스토리보드 또는 참고 영상의 샷 크기를 기준으로 장면별 **시작·중간·끝** 프레임을 확인합니다. 인물의 위치, 시선 방향, 주요 소품, 공간의 앞뒤 관계가 읽히는지 살펴봅니다.
- 렌즈 숫자만 맞추지 말고 렌즈와 피사체까지의 거리를 함께 조정합니다. 카메라가 모형·벽·콘솔 안에 들어가거나, 의도하지 않은 표면이 화면 대부분을 가리지 않도록 합니다.
- 인물은 반드시 얼굴·머리·몸통·팔·다리·관절이 구분되지 않는 단일 캡슐로 표현합니다. 사람형 모형이나 리깅을 추가하지 않습니다. 클로즈업은 캡슐의 위치와 크기, 프레이밍을 기준으로 확인하고, 얼굴·손동작은 별도 이미지 레퍼런스와 프롬프트로 설명합니다.
- 바닥·소품·인물 클로즈업에서는 다른 모형이 시선을 막지 않는지 특히 확인합니다. 특정 프레임만 보고 넘어가지 말고 전체 MP4도 재생합니다.
- 원본과 수정본은 별도 파일로 보관합니다. 새로운 블로킹을 HappyWan에 사용하려면 러너의 참조 경로와 이미지·프롬프트를 별도로 확인합니다. 기존 생성 영상의 구도나 같은 결과를 보장하지 않습니다.

## 9. HappyWan 입력 준비

### 9-1. 먼저 dry-run

프로젝트 루트와 활성화된 Python 환경에서 실행합니다.

```bash
bash scripts/run_happywan.sh projects/signal_zero --dry-run
```

이 과정은 이미지 수, 블로킹 MP4 존재, 프롬프트 등을 확인하고 준비된 설정을 출력합니다. 실제 유료 생성 요청을 보내지 않습니다. 현재 코드에서 **첫 번째 인자는 프로젝트 경로**입니다. `bash scripts/run_happywan.sh --dry-run`처럼 옵션만 첫 번째로 전달하면 경로로 해석되므로 위 명령을 사용하세요.

Dry-run은 서버에 요청하지 않습니다. 따라서 로그인, 모델 가용성, API 스키마, 실제 미디어 업로드 또는 결과 품질이 검증되었다는 뜻은 아닙니다.

### 9-2. Higgsfield CLI 설치와 로그인

실제 생성 요청이 필요한 경우에만 다음 과정을 진행합니다. [공식 CLI 설정 안내](https://higgsfield.ai/enterprise-help-center/platform/integrations)를 먼저 확인하세요. Node.js/npm이 준비되어 있다면 공식 안내의 npm 설치 방식을 사용할 수 있습니다.

```bash
npm install -g @higgsfield/cli
higgsfield --help
higgsfield auth login
higgsfield account status
```

로그인은 브라우저에서 완료합니다. 사용하는 계정의 접근 권한과 크레딧을 확인하세요. 인증 정보나 토큰을 프로젝트 파일과 함께 공유하지 마세요.

이 프로젝트 스크립트는 `higgsfield generate create happy_wan`과 이미지·영상 참조 옵션을 사용하도록 작성되어 있습니다. 서비스의 모델 이름, 설정, 사용 조건은 바뀔 수 있으므로 실제 전송 전에 설치한 CLI의 도움말과 모델 정보를 확인하세요.

```bash
higgsfield model list
higgsfield model get happy_wan
higgsfield generate create --help
```

현재 스크립트의 45초, 16:9, 720p, 오디오 생성, 이미지·영상 참조 옵션이 계정에서 사용 가능한 스키마와 맞는지 확인해야 합니다. 지원하지 않으면 스크립트를 그대로 실행하지 말고 해당 서비스의 현재 안내에 맞게 조정하세요. CLI 인증과 모델 조회 자체는 생성 제출을 대신하지 않습니다.

### 9-3. 실제 요청

**아래 명령은 외부 서비스에 파일과 프롬프트를 전송하며 크레딧이 차감될 수 있습니다.** 콘텐츠, 이미지 순서, 계정과 비용 조건을 확인한 후 의도할 때만 실행하세요.

```bash
bash scripts/run_happywan.sh projects/signal_zero --execute
```

현재 러너는 `--wait` 없이 요청을 제출하도록 작성되어 있습니다. 따라서 명령이 끝나도 영상 생성이 끝났다는 뜻은 아닙니다. CLI가 반환한 작업 정보를 보관하고 `higgsfield generate --help` 및 서비스의 Assets 화면에서 상태와 결과를 확인하세요. 중복 요청을 피하려면 상태 확인 없이 같은 명령을 반복하지 마세요.

## 10. 자동 시각 QA

이 과정은 선택 사항입니다. Python Playwright와 별도 Chromium 브라우저를 설치하고, 빌드된 웹 프리비즈를 열어 17개 비트와 콘솔 오류를 확인하고 스크린샷 5장을 저장합니다. [Playwright Python 설치 안내](https://playwright.dev/python/docs/intro)를 참고하세요.

```bash
source .venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
cd previs-studio
npm run build
cd ..
```

QA 스크립트는 자신의 위치를 기준으로 프로젝트 루트를 찾습니다. 다만 이 검사는 개인 예제의 17개 비트와 파일 구성을 사용하므로, 공개 저장소만 받은 상태에서는 별도 타임라인 자료를 준비해야 합니다.

이제 프로젝트 루트에서 실행합니다.

```bash
python3 scripts/qa_previs.py
```

정상적으로 실행되면 `projects/signal_zero/qa/`에 스크린샷을 저장합니다. **기존 같은 이름의 QA 이미지는 덮어씁니다.** `WARN: playwright python package not installed; skipping`은 통과가 아니라 검사를 건너뛴 것입니다. `PASS`와 캡처 메시지를 확인하고 스크린샷도 직접 살펴보세요. 이 검사는 실제 HappyWan 생성 영상을 평가하지 않습니다. 포트 `4179`가 이미 사용 중이면 서버 시작에 실패할 수 있습니다.

## 11. 새 작품으로 확장하기

1. `projects/signal_zero/`를 복사해 새 프로젝트 폴더를 만듭니다. 원본을 보존하세요.
2. 새 작품의 이야기, 등장인물, 공간, 소품을 정하고 `storyboard.md`와 `VIDEO.md`를 수정합니다.
3. `master_sheets.json`의 개체와 그리드·칩 이름을 바꾸고 실제 원본 시트를 준비합니다.
4. `beats.json`의 시간, 렌즈, 카메라 위치, 인물 위치와 대사 등을 수정합니다.
5. 이미지 슬라이싱과 검증을 실행합니다. 기존 칩이 새 프로젝트에 남아 있으면 개수와 매핑이 틀어질 수 있으므로 직접 점검합니다.
6. 새 블로킹 영상을 렌더링하고 프리비즈 타임라인 파일도 일치시킵니다.
7. `prompt_onepass.txt`의 장면 시간과 대사, 이미지 번호를 검토하고 dry-run을 실행합니다.

**현재 스크립트는 완전한 범용 프로젝트 생성기가 아닙니다.** 특히 Blender 출력 파일명과 HappyWan 러너의 블로킹 파일명이 `signal_zero_blocking_45s.mp4`로 고정되어 있고, Previs Studio는 `public/beats.json` 하나를 읽습니다. 자동 QA도 SIGNAL ZERO의 17개 비트와 캡처 시점을 기준으로 합니다. 새 작품을 만들 때는 해당 경로·파일명·QA 기대값을 검토해 코드와 함께 맞춰야 합니다.

프롬프트 작성 기준은 [pipeline/master-prompt-template.md](pipeline/master-prompt-template.md), 텐션 프로파일은 `pipeline/tension-profiles.json`을 참고하세요.

## 12. 스킬과 AI 에이전트

`.agents/skills/`는 Codex 등 호환 에이전트가 읽을 수 있는 **작업 지침**입니다. Blender나 FFmpeg 같은 프로그램 자체가 아니며, 스킬만 복사해도 해당 프로그램이 설치되는 것은 아닙니다. 반대로 에이전트 없이도 위 명령을 직접 실행할 수 있습니다.

이 프로젝트에 있는 주요 스킬:

- 카메라와 연출: `shot-director`, `blender-cameras`, `camera-cinematography`
- 사전 시각화: `scenario-blender-previs-storyboard`
- 웹 3D: `threejs-fundamentals`, `threejs-animation`, `threejs-lighting`, `threejs-shaders`
- 영상 분석 및 처리: `rea-video`, `watch`, `ffmpeg`, `still-to-film`
- 웹 UI 점검: `webapp-testing`

프로젝트 폴더를 복사할 때 `.agents/skills/`의 실제 파일도 함께 옮기세요. `skills-lock.json`은 일부 스킬의 출처와 버전 기록이며, 이 파일만으로 모든 스킬 파일이 자동 설치되는 것은 아닙니다. 특정 에이전트가 `.agents/skills/`를 자동 검색하는지는 해당 도구의 안내를 확인하세요. 일부 스킬은 추가 도구·패키지·계정을 요구할 수 있으므로 각 `SKILL.md`를 먼저 읽습니다.

Higgsfield 에이전트 스킬을 별도로 설치하고 싶다면 [공식 설치 안내](https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-access-higgsfield-via-cli)를 참고하세요. CLI만 수동으로 사용할 때 AI 에이전트 스킬 설치가 필수인 것은 아닙니다.

## 13. 문제 해결

### `command not found: brew`, `node`, `python3`, `ffmpeg`, `higgsfield`

해당 프로그램이 설치되어 있는지와 현재 터미널의 PATH를 확인합니다.

```bash
command -v brew
command -v node
command -v python3
command -v ffmpeg
command -v higgsfield
```

출력이 없는 항목은 설치와 PATH 설정을 다시 확인하고 터미널을 새로 엽니다. `higgsfield`는 실제 생성 요청을 할 때만 필요합니다.

### `No module named PIL`

프로젝트 루트에서 가상환경을 활성화하고 `python -m pip install Pillow`를 실행합니다. `which python3`으로 실행 중인 Python을 확인하세요.

### Blender에서 `No module named bpy`

스크립트를 일반 Python이 아니라 8번의 Blender 실행 파일을 통해 실행하세요. `bpy`는 Blender의 Python 환경에서 제공됩니다.

### Blender 렌더는 되었는데 `ffmpeg not found on PATH`

`ffmpeg -version`을 터미널에서 확인하고 설치·PATH를 수정한 뒤 다시 실행합니다. 코드상 FFmpeg 확인은 프레임 렌더링 뒤에 이뤄지므로 사전에 확인하는 것이 좋습니다.

### 브라우저가 열리지 않거나 화면이 비어 있음

`npm ci` 성공 여부, `npm run dev`가 계속 실행 중인지, 터미널에 출력된 URL을 열었는지 확인합니다. `previs-studio/public/beats.json`이 존재해야 합니다. 브라우저의 WebGL 지원과 개발자 도구의 오류도 확인하세요.

### `EADDRINUSE` 또는 포트 충돌

기존 개발 서버를 종료하거나 `npm run dev -- --port 5174`처럼 다른 포트를 사용합니다. 자동 QA는 4179 포트를 고정 사용합니다.

### QA에서 Playwright가 없다고 나오거나 브라우저 실행에 실패함

사용 중인 Python 가상환경에서 `python -m pip install playwright`와 `python -m playwright install chromium`을 실행합니다. 경고 후 종료되더라도 검사가 실행되지 않았다면 통과로 간주하지 마세요.

### `Blocking video not found` / 칩이 없다는 오류

`projects/signal_zero/assets/blocking/`과 `assets/chips/`가 복사되었는지 확인합니다. 없으면 7~8번 단계에서 생성하거나 원본 컴퓨터에서 가져옵니다.

### Higgsfield 인증·모델·매개변수 오류

`higgsfield account status`로 로그인 상태를 확인하고 필요하면 다시 로그인합니다. `higgsfield model get happy_wan`과 현재 서비스 안내로 모델 접근과 스키마를 확인하세요. CLI 버전, 계정, 서비스 기능이 변경되었을 수 있으므로 로컬 dry-run 성공만으로 실제 전송을 보장할 수 없습니다.

## 14. 주요 파일

| 경로 | 용도 |
|---|---|
| `PRD.md`, `EXP.md`, `GLOSSARY.md` | 개인 문서. 공개 저장소에 포함되지 않음 |
| `projects/signal_zero/` | 개인 스토리보드·이미지·영상·설정. 공개 저장소에 포함되지 않음 |
| [previs-studio/](previs-studio/) | 브라우저 3D 프리비즈 |
| [scripts/slice_sheets.py](scripts/slice_sheets.py) | 마스터 시트 자동 크롭 |
| [scripts/validate_budget.py](scripts/validate_budget.py) | 개체와 칩 수 확인 |
| [scripts/blender/build_blocking.py](scripts/blender/build_blocking.py) | Blender 장면과 블로킹 영상 생성 |
| [scripts/run_happywan.sh](scripts/run_happywan.sh) | 입력 검사 및 HappyWan 요청 준비 |
| [scripts/qa_previs.py](scripts/qa_previs.py) | 브라우저 자동 QA |
