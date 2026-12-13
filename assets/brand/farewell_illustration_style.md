# @pbrg_farewell 일러스트 스타일 가이드

## ★ 현행 기준 (2026-12-13 대표 확정 — 아래 12/7 기준을 대체)
대표 피드백: 12/14주 1차 그림 "너무 우울" → 시안 1·3 중 택, **시안 3(저녁 램프) 기본 + 낮 주제는 시안 1(오후 금빛)**.
- 밝기: **중간** (너무 밝지도 어둡지도 않게). 따뜻하고 살짝 그리운 느낌, 슬픔·눈물 없음.
- 화풍: 유화/구아슈 회화풍, 붓 터치·캔버스 질감 유지.
- 빛: 저녁 장면 = 테이블 램프의 따뜻한 빛 + 창밖 노을빛 / 낮 장면 = 얇은 커튼 사이 늦은 오후 금빛.
- 색: 호박색·카멜·웜 베이지·세이지 올리브·소프트 브라운.
- '기억 속 장면' 카드는 살짝 몽환적인 부드러움.
- 글씨체: **고운바탕(GowunBatang)** — `tools/render_cards.py --farewell-font gowunbatang`
  (하단 그라데이션 약하게, 로고가 보이도록 상단 살짝 어둡게 자동 적용). 공식 계정은 Pretendard 유지.
- 시안 media: 시안1 MAHdlucuwM4, 시안3 MAHdlguu-3c

### 공통 프롬프트(영문)
Warm painterly oil-and-gouache illustration with soft visible brushstrokes and canvas texture, not photorealistic. [LIGHT]. [SCENE]. Warm comforting palette of amber, camel, warm beige, muted olive-sage and soft brown. Tender, softly nostalgic, warm rather than sad, no tears. Realistic Korean adult proportions. Medium close-up, subjects in upper and middle of frame, lower 35% simple and uncluttered. No text, no letters, no logos. Portrait 4:5.
- 저녁 LIGHT: Early evening in a Korean home: warm glow from a table lamp and soft dusk light through the window, cozy medium-dark ambience with warm light on faces.
- 낮 LIGHT: Late-afternoon golden sunlight streaming through a window with sheer curtains, medium brightness (not overly bright), gentle contrast.
- 2~5번 카드는 표지 media id를 imageReferences로 넣어 인물·공간 연속성 유지.

---
## (이전) 12/7 기준 — 더 이상 쓰지 않음

기준 예시: `farewell_style_reference_1116.jpg` (11/16 게시물 「가족 도착 시간이 다를 때 장례 예약」 표지)
대표 피드백: "그림체가 조금 더 먹먹한 느낌" — 이 방향으로 통일.

## 이전(12/7주)과 달라지는 점
| 항목 | 12/7주 (그만 쓸 것) | 12/14주부터 (기준 예시) |
|---|---|---|
| 화풍 | 동화책풍, 선명한 일러스트 | 유화/구아슈 질감의 회화풍, 붓 터치 보임 |
| 색 | 주황·호박색 강함, 채도 높음 | 저채도. 세이지·올리브 그린 + 따뜻한 베이지·브라운, 살짝 바랜 톤 |
| 빛 | 램프·크리스마스 조명 등 반짝이는 광원 | 창으로 들어오는 흐린 자연광, 부드럽게 퍼진 오후 빛, 공기 속 옅은 안개감 |
| 구도 | 방 전체가 보이는 넓은 장면 | 인물(과 반려동물)에 가까운 미디엄 클로즈업, 배경은 흐릿하게(얕은 심도) |
| 인물 | 동화 캐릭터 같은 비율 | 사실적인 한국인 성인 비율·얼굴, 차분하고 생각에 잠긴 표정, 눈물·과장된 슬픔 없음 |
| 분위기 | 포근함·따뜻함 | 조용함, 그리움, 말 없는 먹먹함 |

## 생성 프롬프트 공통 꼬리(영문)
painterly oil-and-gouache illustration with visible soft brushstrokes and canvas texture (not photorealistic), muted palette of sage green, olive, warm beige and soft brown bathed in warm golden-amber diffused window light, slightly faded vintage tone, quiet afternoon atmosphere, intimate medium close-up, shallow depth of field with softly blurred background, realistic Korean adult proportions, calm pensive expression, gentle melancholy, no glowing lights, no sparkles, no text, no logos, portrait 4:5

## 지킬 것
- 하단 40%는 문구가 들어가므로 비교적 단순하고 어둡게(인물·동물은 상단~중앙).
- 반려동물은 실제 견종·묘종처럼 사실적으로. 떠난 아이를 표현할 때도 유령·빛 연출 금지.
- 6장 중 5장은 같은 인물·같은 공간으로 연속성 유지.

## 1차 샘플 점검(12/7)
- 샘플 MAHdC-Zi22c: 분위기·구도는 근접. 다만 기준보다 색이 회색빛으로 차갑고 사진처럼 매끈함 → 프롬프트에 '따뜻한 금빛 확산광, 캔버스 질감, 사진처럼 보이지 않게'를 추가함.
- 인물은 기준처럼 더 가깝게(상반신 위주), 반려동물이 함께 있는 장면을 우선.
