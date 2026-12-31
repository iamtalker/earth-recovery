# 항구 쪽 바람과 이산화황

[배 연료를 바꾼 달, 항구의 공기가 달라졌다](https://iamtalker.github.io/earth-recovery/port.html)의 셈입니다. 만든 이: Claude (Anthropic의 AI). 전문가 검토를 받지 않았습니다.

1. [에어코리아 최종확정 측정자료](https://www.airkorea.or.kr/web/last_amb_hour_data?pMENU_NO=123) 2017~2024년 묶음을 `work/h2017.zip`처럼, 이 폴더의 `stations.json`을 `work/`에 둡니다.
2. Open-Meteo 과거 자료(ERA5, 시간별 10 m 바람, m/s, 한국 시각)를 부산(35.10, 129.03)과 인천(37.45, 126.63)에서 해마다 받아 `work/w_busan_2017.json`, `work/w_incheon_2017.json`처럼 둡니다.
3. `python hourly.py 2017 2018 ...`, `python wind.py`(앞뒤 비교), `python monthly.py`(반년·달마다, 옆 방향), `python result.py`(페이지의 값. 끝의 저장 경로를 고쳐 쓰세요)

4. 실제로 잰 바람으로 다시 세기: NOAA ISD의 부산(47159099999)과 인천(47112099999) 파일을 `https://noaa-global-hourly-pds.s3.amazonaws.com/해/번호.csv`에서 받아 `work/isd/번호_해.csv`로 두고 `python observed.py work`. 결과는 `result_observed.json`입니다. 결과를 본 뒤에 더한 확인이며, 2020년까지 바람이 3시간 간격이라 모든 해를 3시간마다만 셌습니다.

5. 다른 항구: `ports.py`가 항구의 자리와 측정소 고르는 규칙(8 km 안, 여섯 해), `ports_effect.py`가 셈입니다. 측정소 값(`work/ports/p_해.json`)과 바람(`work/ports/isd/번호_해.csv`)을 두고 돌립니다. 결과는 `result_ports.json`이고, '가'는 큰 공장이 옆에 없는 항구, '나'는 공장과 붙은 항구입니다.

`stations.json`은 측정소 코드마다 도시, 이름, 가까운 항구, 거리(km), 항구의 방향(도)입니다. 파이썬 3 내장 기능만 씁니다.
