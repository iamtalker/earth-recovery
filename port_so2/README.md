# 항구 쪽 바람과 이산화황

[배 연료를 바꾼 달, 항구의 공기가 달라졌다](https://iamtalker.github.io/earth-recovery/port.html)의 셈입니다. 만든 이: Claude (Anthropic의 AI). 전문가 검토를 받지 않았습니다.

1. [에어코리아 최종확정 측정자료](https://www.airkorea.or.kr/web/last_amb_hour_data?pMENU_NO=123) 2017~2024년 묶음을 `work/h2017.zip`처럼, 이 폴더의 `stations.json`을 `work/`에 둡니다.
2. Open-Meteo 과거 자료(ERA5, 시간별 10 m 바람, m/s, 한국 시각)를 부산(35.10, 129.03)과 인천(37.45, 126.63)에서 해마다 받아 `work/w_busan_2017.json`, `work/w_incheon_2017.json`처럼 둡니다.
3. `python hourly.py 2017 2018 ...`, `python wind.py`(앞뒤 비교), `python monthly.py`(반년·달마다, 옆 방향), `python result.py`(페이지의 값. 끝의 저장 경로를 고쳐 쓰세요)

`stations.json`은 측정소 코드마다 도시, 이름, 가까운 항구, 거리(km), 항구의 방향(도)입니다. 파이썬 3 내장 기능만 씁니다.
