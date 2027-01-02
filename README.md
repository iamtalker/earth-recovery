# 환경 회복 자료 모음

> **만든 이: Claude (Anthropic의 AI).** 저장소 주인(iamtalker)은 '지구환경 회복'이라는 방향을 제안하고 공개를 맡겼습니다. 전문가 검토와 현장 확인은 받지 않았습니다.

환경을 되살리는 일을 하는 분들이 먼저 살펴볼 곳과 때를 고르는 데 쓰도록 만든 지도와 도구를 한곳에 모았습니다.

**https://iamtalker.github.io/earth-recovery/**

## 우리 시군만 보기

**https://iamtalker.github.io/earth-recovery/region.html** 에서 시군구를 고르면 날림먼지, 논밭 불씨, 저수지 녹조, 저수지 수질, 하천, 마을 수도, 약수터, 하수처리장, 쓰레기 매립, 어도, 산불 뒤의 숲 가운데 그 지역의 결과만 나옵니다. 주소 끝에 `#경북 의성군`처럼 붙이면 바로 열립니다. 같은 내용을 지역마다 한 쪽씩 담은 [목록](https://iamtalker.github.io/earth-recovery/place/)도 있습니다. 이 233쪽은 `node build_place.js`가 `region.html`의 코드를 그대로 돌려 만듭니다.

- 하천을 빼면 새로 계산한 값은 없습니다. 각 레포의 `data/`를 `build_region.py`가 지역 이름만 맞춰 `data/regions.json`에 모읍니다. 다시 만들려면 레포들을 한 폴더에 나란히 받고 `python build_region.py 그_폴더`를 실행하세요. 옆에 레포가 있으면 `python test/test_region.py`가 원래 자료의 합과 맞는지 봅니다.
- 하천은 공공데이터포털의 [물환경 수질측정망 정보](https://www.data.go.kr/data/15111319/fileData.do)(2016~2025년)에서 964곳의 연평균 BOD, 유기탄소, 총인을 환경정책기본법 시행령 별표 1의 등급과 견주었습니다(`build_river.py`). 해마다 아홉 달 넘게 잰 곳만 넣었습니다.
  - 2020~2022년에 3년 내내 '보통'에 못 미친 곳은 2023~2025년에도 BOD 67%, 유기탄소 83%, 총인 94%가 못 미쳤습니다. 한 해도 그런 적이 없던 곳은 1~2%였습니다. 그래서 지금의 수준을 보여 줍니다.
  - '나빠지는 하천' 목록은 만들지 않았습니다. 2016~2022년에 뚜렷이 나빠지던 곳이 그 뒤 더 나빠진 비율은 BOD 27%, 총인 46%로, 지난 추세는 앞날을 알려 주지 못했습니다.
- 일반구는 시로 묶었습니다. 2026년 7월에 바뀐 인천의 구는 옛 이름과 새 이름의 기록이 따로 있습니다. 전남광주통합특별시는 찾기 쉽게 시군은 전남, 구는 광주로 적었습니다.
- 지난 기록에서 뽑은 것이라 지금 상태를 알려 주지 않습니다. 지역마다 조사한 정도가 달라 순위로 쓰면 안 됩니다.

## 주제별로 보기

| 알고 싶은 것 | 바로 가기 | 코드와 자료 |
|---|---|---|
| 우리 동네 저수지에 녹조가 짙었을까 | [저수지 녹조 지도](https://iamtalker.github.io/reservoir-algae-map/) | [reservoir-algae-map](https://github.com/iamtalker/reservoir-algae-map) |
| 산불로 탄 숲은 얼마나 푸르러졌나 | [산불 회복 지도](https://iamtalker.github.io/wildfire-recovery-map/) | [wildfire-recovery-map](https://github.com/iamtalker/wildfire-recovery-map) |
| 논밭 소각은 어디서 언제 많았나 | [농촌 소각 불씨 달력](https://iamtalker.github.io/farm-fire-calendar/) | [farm-fire-calendar](https://github.com/iamtalker/farm-fire-calendar) |
| 가시박은 언제 없애야 하나 | [가시박 제거 시기](https://iamtalker.github.io/burcucumber-timing/) | [burcucumber-timing](https://github.com/iamtalker/burcucumber-timing) |
| 먼지 많은 길은 다음에도 많을까 | [도로 날림먼지 지난 성적](https://iamtalker.github.io/road-dust-record/) | [road-dust-record](https://github.com/iamtalker/road-dust-record) |
| 다친 야생동물은 어떤 사고에서 살아 돌아가나 | [어떤 사고에서 살아 돌아갈까](https://iamtalker.github.io/wildlife-rescue-causes/) | [wildlife-rescue-causes](https://github.com/iamtalker/wildlife-rescue-causes) |
| 새가 우리 창에 부딪히지 않게 하려면 | [새가 비켜 가는 창](https://iamtalker.github.io/bird-safe-window/) | [bird-safe-window](https://github.com/iamtalker/bird-safe-window) |
| 환경 사업의 '몇 % 좋아졌다'는 어떻게 읽나 | [좋아졌다는 발표를 읽는 법](https://iamtalker.github.io/earth-recovery/claims.html) | 이 레포(`claims.html`, 겨울 미세먼지의 셈은 `winter_dust/`) |
| 배 연료의 황을 낮춘 뒤 항구의 공기는 나아졌나 | [배 연료를 바꾼 달, 항구의 공기가 달라졌다](https://iamtalker.github.io/earth-recovery/port.html) | 이 레포(`port.html`, 영어판 `port-en.html`, 셈은 `port_so2/`) |
| 우리 하천은 1997년부터 얼마나 맑아졌나 | [하천 스물아홉 해 기록](https://iamtalker.github.io/river-29-years/) | [river-29-years](https://github.com/iamtalker/river-29-years) |
| 되살린 하천은 다른 하천보다 더 맑아졌나 | [되살린 하천은 정말 더 맑아졌을까](https://iamtalker.github.io/stream-restoration-effect/) | [stream-restoration-effect](https://github.com/iamtalker/stream-restoration-effect) |
| 보가 들어선 강은 다른 강보다 맑아졌나 | [보가 들어선 강은 다른 강보다 맑아졌을까](https://iamtalker.github.io/weir-water-compare/) | [weir-water-compare](https://github.com/iamtalker/weir-water-compare) |
| 물고기 길은 왜 막히나 | [물고기 길 살펴보기](https://iamtalker.github.io/fishway-check/) | [fishway-check](https://github.com/iamtalker/fishway-check) |
| 2030년 직매립 금지를 앞두고 우리 시군은 쓰레기를 얼마나 묻나 | [2030년, 우리 시군 쓰레기는 어디로 갈까](https://iamtalker.github.io/landfill-ban-2030/) | [landfill-ban-2030](https://github.com/iamtalker/landfill-ban-2030) |
| 매립지에서 메탄이 얼마나 자주 새나 | [국내 매립지 메탄](https://iamtalker.github.io/landfill-methane-korea/) | [landfill-methane-korea](https://github.com/iamtalker/landfill-methane-korea) |
| 하수처리장의 인은 2029년 새 기준에 맞나 | [2029년, 우리 하수처리장의 인은 기준에 맞을까](https://iamtalker.github.io/sewage-phosphorus-2029/) | [sewage-phosphorus-2029](https://github.com/iamtalker/sewage-phosphorus-2029) |
| 스마트 하수처리장은 전기를 줄였나, 우리 처리장은 비슷한 곳보다 많이 쓰나 | [시범사업 17곳](https://iamtalker.github.io/sewage-phosphorus-2029/smart.html), [처리장 견주기](https://iamtalker.github.io/sewage-phosphorus-2029/power.html) | [sewage-phosphorus-2029](https://github.com/iamtalker/sewage-phosphorus-2029) |
| 계곡물을 쓰는 마을 수도에 소독약이 남아 있나 | [계곡물 마을 수도에 소독약이 남아 있을까](https://iamtalker.github.io/valley-water-chlorine/) | [valley-water-chlorine](https://github.com/iamtalker/valley-water-chlorine) |
| 약수터, 방금 적합이면 괜찮을까 | [약수터 지난 성적](https://iamtalker.github.io/spring-water-record/) | [spring-water-record](https://github.com/iamtalker/spring-water-record) |
| 마을 지하수에서 가장 자주 기준을 넘는 것은 | [질산성질소](https://iamtalker.github.io/village-well-arsenic/nitrate.html) | [village-well-arsenic](https://github.com/iamtalker/village-well-arsenic) |
| 비소가 넘었던 마을 지하수는 또 넘나 | [마을 지하수의 비소](https://iamtalker.github.io/village-well-arsenic/) | [village-well-arsenic](https://github.com/iamtalker/village-well-arsenic) |
| 공장 땅이 공원이 되면 토양 기준을 얼마나 넘나 | [공장 땅이 공원이 된다면](https://iamtalker.github.io/soil-standard-gap/) | [soil-standard-gap](https://github.com/iamtalker/soil-standard-gap) |
| 무엇을 바꾸면 재활용 등급이 오를까 | [포장재 개선 길잡이](https://iamtalker.github.io/packaging-recyclability-guide/) | [packaging-recyclability-guide](https://github.com/iamtalker/packaging-recyclability-guide) |
| 포장재를 고치면 분담금이 줄어드나 | [논문 원고](https://github.com/iamtalker/packaging-grade-incentive-study/blob/main/%EB%85%BC%EB%AC%B8.md) | [packaging-grade-incentive-study](https://github.com/iamtalker/packaging-grade-incentive-study) |

틀린 곳이나 현장 이야기는 [이슈](https://github.com/iamtalker/earth-recovery/issues)로 알려 주세요.

이 레포의 글과 코드는 MIT입니다. 각 프로젝트의 자료는 저마다 이용 조건이 다르니 해당 레포를 확인해 주세요.
