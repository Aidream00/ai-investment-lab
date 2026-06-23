# 데이터 흐름 설계

## 1. 현재 상태

### 1.1 수집 가능한 데이터
| 데이터 | 소스 | 상태 | 주기 |
|--------|------|------|------|
| 주가 OHLCV | Yahoo Finance (yfinance) | ✅ 일봉 | 매일 |
| 기업 코드 | DART corpCode.xml | ✅ 118,313건 | 수동 |
| 재무제표 | DART OpenAPI | ✅ PER/PBR/ROE 등 | 분기 |
| 뉴스 | 미구현 | ❌ | - |
| 공시 | DART (부분) | ⚠️ ZIP 파싱만 | 실시간 |

### 1.2 저장 구조
| 저장소 | 용도 | 상태 |
|--------|------|------|
| PostgreSQL | 정형 데이터 (분석, 거래, 메모리) | ✅ |
| SQLite (init) | 초기 기업 코드 인덱스 | ✅ |
| Qdrant | 벡터 임베딩 (뉴스, 분석) | ✅ |
| .env | DART API 키 | ✅ |

---

## 2. 이상적인 데이터 흐름 (실전 감안)

```
[실시간 데이터]
    ├─ 주식 체결가 (분봉)      → 야후파이낸스 / 한국투자증권 API
    ├─ 거래량                   → 위와 동일
    └─ 호가/수정주가            → 필요시 보강

[일별 데이터]
    ├─ DART 공시                → 자동 수집/분류
    ├─ 뉴스 RSS                 → 네이버, 연합, 경제지
    └─ 외국인/기관 수급         → KRX 공개 데이터

[정적 데이터]
    ├─ 재무제표 (DART)          → 분기별
    ├─ 기업 개요                → DART + 보강
    └─ 산업 분류                → 톰슨 로이터 등

[LLM 분석]
    ├─ 뉴스 감성 분석           → Qwen3 8B
    ├─ 공시 중요도 분류         → Qwen3 8B
    ├─ 재무 해석                → Qwen3 8B
    └─ 기술적 지표 해석         → Qwen3 8B (규칙 + LLM)

[저장]
    ├─ 정형: PostgreSQL
    ├─ 벡터: Qdrant
    └── memory: SQLite -> PostgreSQL 마이그레이션 예정
```

---

## 3. 각 단계별 개선안

### 3.1 실시간 데이터 보강
**문제**: yfinance는 일봉만 제공, 분봉 없음

**해법 3가지 (우선순위 순)**
1. `FinanceDataReader` - 국내 주식 분봉 지원 (무료)
2. `pykrx` - KRX 공식 데이터 (일봉 + 기관)
3. KRX Open API 직접 호출

**권장**: pykrx + FinanceDataReader 조합
```python
# 예시 (실제 코드는 아님)
import FinanceDataReader as fdr
df_minute = fdr.DataReader(symbol, start, end, timeframe='1m')

import pykrx
df_krx = pykrx.stock.get_market_ohlcv_by_date(fromdate, todate, '005930')
```

### 3.2 뉴스/공시 데이터 개선
**문제**: 뉴스 수집 파이프라인 없음, 공시는 ZIP 파싱만

**해법**
1. RSS 피드 연동 (네이버, 연합)
2. 감성 분석 자동화
   - 사전 기반 감성사전 (KNLP)
   - LLM 기반 감성 점수화
3. 공시 자동 분류
   - 중요도 A/B/C 자동 태깅
   - DART API의 `corpCode` 활용 확장

### 3.3 Qdrant 실제 활용
**문제**: 컬렉션만 생성되고 실제 임베딩/검색 미구현

**해법**
```python
# 뉴스 임베딩 예시
from qdrant_client import QdrantClient

client = QdrantClient("localhost", port=6333)
# 텍스트를 임베딩 (로컬 모델 또는 Ollama)
embedding = embed_text(news_text)  # 실제 임베딩 함수 필요
client.upsert(
    collection_name="news_analysis",
    points=[{"id": doc_id, "vector": embedding, "payload": {"text": news_text, "date": "...", "sentiment": "..."}}]
)
```

### 3.4 워크플로우 자동화 (n8n)
**문제**: n8n 컨테이너는 있지만 실제 워크플로우 없음

**권장 워크플로우**
```
1. 매일 18:00 (장 마감 후)
   - DART 당일 공시 수집
   - 뉴스 수집
   → LLM 분석 → PostgreSQL 저장

2. 매일 09:00 (장 시작 전)
   - 전일 분석 요약
   - 당일 주목 종목 스크리닝
   → 텔레그램 리포트 전송

3. 실시간 (매 5분)
   - VWAP + 거래량 스캔
   - 조건 만족시 알림
```

---

## 4. 기술적 개선 필요사항

### 4.1 필수
- [ ] 분봉 데이터 수집기 (FinanceDataReader/pykrx)
- [ ] RSI/VWAP/거래량 지표 계산 모듈
- [ ] 뉴스 RSS 수집기
- [ ] Qdrant 실제 임베딩/검색 로직
- [ ] n8n 워크플로우 최소 2개

### 4.2 권장
- [ ] 외부 데이터 API 키 관리체계 (KRX, 네이버)
- [ ] 데이터 품질 검증 로직
- [ ] 에러 복구/재시도 메커니즘
- [ ] 로그/모니터링 (Grafana 검토)

### 4.3 나중에 (미니PC)
- [ ] 24시간 자동 실행
- [ ] 실시간 데이터 스트리밍
- [ ] 다중 종목 동시 스캐닝
- [ ] 알림 시스템 고도화

---

## 5. 리스크와 대응

| 리스크 | 영향 | 대응 |
|--------|------|------|
| yfinance 분봉 없음 | 단타 전략 불가 | pykrx/FDR 도입 |
| 뉴스 API 없음 | 감성 분석 한계 | RSS + LLM |
| LLM 응답 느림 | 실시간 분석 불가 | 규칙 우선, LLM 보조 |
| GPU 없음 | 분석 속도 저하 | CPU 최적화 + 배치 처리 |
| 과최적화 | 실제 수익 부진 | Out-of-sample 테스트 |

---

## 6. 다음 액션
1. `STRATEGY.md` 검토
2. `docs/ROADMAP.md` 작성 (구체적 일정)
3. 분봉 데이터 수집기 PoC
4. 뉴스 RSS 수집기 PoC
