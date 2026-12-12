# HappyWan 45s One-Pass Master Prompt Template (13-Section Architecture)

모든 45초 이하 `One-Pass Block` SF 시네마틱 작품은 아래 13개 섹션 구조를 표준으로 작성한다.

1. **OPENING DIRECTIVE**: 총 샷 수, 총 길이(45s), `Hard cuts, no transitions, no dissolves`, 재생 속도(실시간/특정 샷 슬로모션), 핵심 프레이밍 및 일관 환경 룰 1문단 선언.
2. **Style / Texture / Skin**:
   - 실사 세트·실물 소품·대형 시네마 카메라(`ARRI Alexa 65`, `180-degree shutter`, `24fps`, `genuine motion blur`, `no flicker, no warping, no morphing`)
   - 네거티브 앵커: `NOT a 3D render, NOT a game cutscene, NOT a cartoon. No digital gloss, no clean surfaces.`
   - 피부 매크로 리얼리즘: 모공, 솜털, 미세 혈관, 땀, 먼지(`no smoothing`).
3. **`NO ON-SCREEN TEXT — CRITICAL`**: 자막·타이틀·로고·인공 UI·REC 타임스탬프 금지. 실제 소품 화면의 서사에 필요한 문자·수치는 예외로 명시하고 `LOCKS`에도 동일하게 적는다.
4. **WORLD / CAUSAL / LIGHTING `CRITICAL` BLOCKS (3~5개)**:
   - 시간대별 조명·대기·긴장감 변화 아크 (예: `0–16s` / `16–34.8s` / `34.8–45s`)
   - 절대 어기면 안 되는 물리/인과 규칙 (예: 캡슐 블로킹 형태 무시, 특정 시점의 정적 브레이크, 캐릭터 행동 제약). 허구적 계기 판독값과 실제로 보이거나 들리는 효과는 구분한다.
5. **`ASSETS` (`@image1` .. `@imageN` 1:1 인덱스 바인딩)**:
   - `run_happywan.sh`가 전달하는 `find | sort` 순서와 정확히 일치하는 `@imageN` 번호 매핑 + `100% match to the references. Never copy studio gray backgrounds.`
6. **`GEOMETRY MAP`**:
   - 180도 법칙, 주요 오브제·광원·인물의 화면 좌/우 위치, 피사체 삼분할선(`left or right third, never dead centre`) 고정.
7. **`CAMERA AND LENSES`**:
   - 핸드헬드/더치 앵글 범위, 렌즈 화각, 얕은 심도, 포커스 브리딩, 클라이맥스/엔딩 특수 무브.
8. **`LIGHT` / `COLOUR` / `ATMOSPHERE`**:
   - 주광원 방향, 색온도 대비(`Level 3 Contrast`), 특정 시점의 광원 소멸 규칙, 먼지/연기/파티클.
9. **`ACTION TIMING` (독립 문단 + `X.Xs HARD CUT` 명시)**:
   - 매 Beat마다 `start–end (SHOT N, framing, lens, position): ...` 독립 문단(3~5문장) + 다음 샷 사이에 반드시 **`X.Xs HARD CUT`** 단독 줄 삽입.
   - 본문 내에서 `@imageN` 직접 호출 + 해부학적 마이크로 표정(Emotion Direction) + 영어 대사(립싱크 안전 규칙).
10. **`PHYSICS`**: 중력, 무게감, 반동, 스파크/파편의 물리적 거동(`Nothing floats or slides`).
11. **`ACTING`**: 캐릭터별 일관된 신체·시선·호흡 연기 원칙 요약.
12. **`AUDIO`**: 시간순 네이티브 다이애제틱 사운드, 대사 억양, 컷 포인트 임팩트, Silence Drop 규칙.
13. **`LOCKS`**: 전체 샷 순서 + 절대 금지 규칙 + `@imageN` 일치 + 엔딩 프레임을 마지막에 한 번 더 체크리스트로 잠금.


## 일관성 검토

- 스토리보드, 프롬프트, 타임라인의 샷 수·시간·대사·계기 수치·구도·시작/종료 전환을 대조한다. 대사와 화면 수치는 같은 상황을 묘사해야 한다.
- 화면 텍스트 금지의 예외, 조명 및 정적의 지속 구간을 모든 섹션에서 동일하게 쓴다. 실제 블로킹 영상과 타임라인이 일치하는지 확인한 뒤 레퍼런스로 사용한다.
- 프로젝트에 내장된 프롬프트 사본이 있다면 실행에 사용하는 `prompt_onepass.txt`와 동기화한다.
- Blender 블로킹 인물은 얼굴·머리·몸통·팔다리·관절이 구분되지 않는 단일 캡슐로 유지한다. 사람형 프록시나 리깅은 사용하지 않는다. 각 샷의 시작·중간·끝에서 캡슐·소품·배경의 위치가 읽히는지 확인하고, 렌즈와 카메라 거리를 조정해 의도하지 않은 모형·벽·콘솔이 화면을 가리지 않게 한다. 얼굴이나 손동작은 이미지 레퍼런스와 프롬프트로 전달한다.
- 블로킹 수정본은 원본과 별도로 보관하고, 프롬프트 및 실제 실행 스크립트가 어떤 버전을 참조하는지 명시한다. 블로킹 프리비즈와 생성 영상은 외형·연기까지 동일하다고 가정하지 않는다.
