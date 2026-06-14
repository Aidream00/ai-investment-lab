# Data Sources - 무료 데이터 소스 목록

## 공식 API (100% 무료)

### 1. DART (전자공시시스템)
- **용도**: 공시, 재무제표, 사업보고서
- **URL**: https://opendart.fss.or.kr/
- **API Key**: 무료 신청 (즉시 발급)
- **제한**: 하루 10,000건
- **데이터**: PER, PBR, ROE, 부채비율, 영업이익, 당기순이익 등

**핵심 엔드포인트:**
- 기업개황: /company.json
- 재무제표: /fnlttSinglAcnt.json
- 주요사항보고: /main.json
- 주식총수: /stockTotqySttus.json

### 2. yfinance (Yahoo Finance)
- **용도**: 해외 주식 데이터 (한국도 제한적 지원)
- **패키지**: `yfinance` (pip install)
- **비용**: 완전 무료
- **제한**: 속도 제한 있음 (딜레이)

**가능한 데이터:**
- 일별/주별/월별 OHLCV
- 배당 정보
- 기업 정보 (한국 일부)

### 3. KRX 정보데이터시스템
- **용도**: 시가총액, 업종, 거래량
- **URL**: http://data.krx.co.kr/
- **비용**: 무료 (웹 크롤링)
- **제한**: 일부 데이터는 다운로드 필요

## RSS 피드 (뉴스)

### 무료 뉴스 RSS 목록

| 소스 | URL | 설명 |
|------|-----|------|
| 연합뉴스 | https://news.yahoo.co.kr/rss/news_ranking.xml | 종합 |
| 매일경제 | https://www.mk.co.kr/rss/30100041/ | 경제 |
| 한국경제 | https://www.hankyung.com/feed | 경제 |
| 파이낸셜뉴스 | https://www.fnnews.com/rss/ | 금융 |
| 이데일리 | https://www.edaily.co.kr/rss/ | 경제 |
| Reuters | https://feeds.reuters.com/news/financebusiness | 해외 |

### 증권사 뉴스 (크롤링)
- 네이버 금융 뉴스
- 다음 증권 뉴스
- 토스증권 뉴스
- 제한: robots.txt 준수 필요

## 크롤링 소스

### 차트/기술적 지표
- **Investing.com**: 환율, 원자재, 해외지수
- **네이버 금융**: 종목 차트 (일부 공개)
- **yahoo finance**: yfinance로 대체 가능

## 유료 (참고용, 지금은 안 씀)

| 서비스 | 비용 | 설명 |
|--------|------|------|
| FnGuide | 월 ~10만원 | 재무데이터 전문 |
| 와이즈리포트 | 월 ~5만원 | 재무/기업분석 |
| 키움 OpenAPI | 무료 티어 제한적 | 실시간 시세 |
| 한국투자증권 | 무료 티어 있음 | 실시간 시세 + API |

## 수집 전략

### Phase 1 (MVP)
1. DART API로 공시/재무 데이터
2. yfinance로 시세/차트
3. RSS로 뉴스 제목 + 링크
4. NLP로 텍스트 분석

### Phase 2 (확장)
1. 증권사 API 연동 (실시간 시세)
2. 웹 크롤링 강화
3. 소셜 데이터 (커뮤니티 감성)

### Phase 3 (고도화)
1. 내부 데이터 확보
2. 커스텀 데이터 소스

## 주의사항

1. **법적 준수**
   - robots.txt 준수
   - 개인정보 수집 주의
   - 상용 이용 시 저작권 확인

2. **기술적 제한**
   - Rate limiting 존재
   - 데이터 품질 검증 필수
   - API 변경 대응 필요
