# Dialogue Re-identification Risk

한 사람의 대화에서 지역, 직업, 나이가 차례로 드러나면 언제 재식별 위험 경보가 발생할까? 이 예제는 매 턴까지 누적된 준식별자 유형을 받아 **IPP(Identifiability Pressure Proxy)** 점수와 경보 여부를 계산한다.

> **근거 논문 · [Applied Sciences 16(8), 3680 (2026)](https://doi.org/10.3390/app16083680)**
>
> 논문 §4.5.2의 IPP 점수식(식 4)과 경보 규칙 RULE_A(식 2)를 구현했다. [논문 서지](#출처)

[점수 함수](ipp_score.py) · [합성 대화](demo.py) · [회귀 테스트](tests/test_ipp_score.py)

## 실행

Python 3.13에서 검증했다. 표준 라이브러리만 사용한다. 이 폴더에서 다음 명령을 실행한다.

```bash
python -X utf8 demo.py
python -X utf8 -m unittest discover -s tests -v
```

데모는 한 가상 화자의 발화에 미리 붙인 속성 라벨을 사용한다. 점수 함수에는 발화 원문이나 실제 개인정보가 전달되지 않는다.

| 턴 | 합성 발화 | 추가한 유형 | 누적 가중치 | 다양성 보너스 | IPP | 경보 |
|---:|---|---|---:|---:|---:|---|
| 1 | 가람시에 살아요. | `LOCATION` | 2.0 | 0.0 | 2.0 | 없음 |
| 2 | 직업은 사서예요. | `OCCUPATION` | 3.5 | 0.5 | 4.0 | 없음 |
| 3 | 올해 서른두 살이에요. | `AGE` | 4.5 | 1.5 | 6.0 | 발생 |

## IPP 계산과 경보 조건

논문 §4.5.2 식 (4)에 따라 한 시점에 한 사람에게 유효한 준식별자 유형의 집합을 $A$, 유형 수를 $d = |A|$로 둔다.

$$
R_{\mathrm{quasi}} = \sum_{a \in A} W_a + 0.5\,\mathbf{1}[d \ge 2] + 1.0\,\mathbf{1}[d \ge 3]
$$

| 가중치 | 준식별자 유형 |
|---:|---|
| 3.0 | `DOB` |
| 2.5 | `ZIP5` |
| 2.0 | `LOCATION` |
| 1.5 | `OCCUPATION`, `ORG`, `SCHOOL` |
| 1.0 | `AGE` |
| 0.5 | `GENDER`, `MARITAL_STATUS`, `FAMILY_STRUCTURE` |

가중치에 별도의 희소도 계수를 곱하지 않는다. 유형이 세 개 이상이면 두 보너스를 모두 더한다. 식 (2)의 **RULE_A는 IPP가 4.5를 초과할 때만** 경보를 낸다.

```python
from ipp_score import compute_ipp_score

result = compute_ipp_score(["ZIP5", "ROLE", "OCCUPATION"])
assert result.score == 4.5  # 2.5 + 1.5 + 0.5
assert not result.is_danger
```

`LOC`, `ROLE`, `ORGANIZATION`, `AGE_BAND`는 각각 `LOCATION`, `OCCUPATION`, `ORG`, `AGE`로 통일한다. 같은 유형을 반복해도 한 번만 센다. 지원하지 않는 라벨에는 `ValueError`가 발생한다. 호출자가 사람별로 현재 유효한 유형을 관리하고 매 턴 전체 집합을 전달한다.

## 검증 범위와 한계

테스트는 10개 유형의 가능한 부분집합 1,024개를 모두 순회한다. 논문 가중치를 0.5점 단위의 정수로 따로 표현해 점수와 경보 여부를 대조한다. 이 검사는 수식 구현의 정확성을 확인한다. 실제 대화에서의 탐지율이나 오탐률을 측정하지 않는다.

IPP는 휴리스틱 위험 지표다. 점수를 재식별 확률로 해석할 수 없으며, 경보가 없더라도 익명성이 보장되지는 않는다. 공개 범위는 IPP와 RULE_A의 독립 참조 구현이다. 원문에서의 개인정보 추출, 인물 연결, 증거 확정, 직접 식별자 규칙(RULE_B), 논문 전체 실험과 원본 데이터는 제외했다.

## 출처

Yeongseop Lee, Seungun Park, Yunsik Son (2026). [Early Detection of Re-Identification Risk in Multi-Turn Dialogues via Entity-Aware Evidence Accumulation](https://www.mdpi.com/2076-3417/16/8/3680). *Applied Sciences*, 16(8), 3680. DOI [10.3390/app16083680](https://doi.org/10.3390/app16083680).
