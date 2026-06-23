"""
Qwen3 8B 연동 모듈
"""
import requests
from typing import Optional, Dict, Any, List

OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "qwen3:8b"


def generate(
    prompt: str,
    model: str = DEFAULT_MODEL,
    system: Optional[str] = None,
    temperature: float = 0.3,
    max_tokens: int = 1024,
    context_length: int = 4096,
    use_gpu: bool = False,
) -> str:
    """Ollama Qwen3 8B로 텍스트 생성"""
    payload: Dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "num_ctx": context_length,
            "num_gpu": 99 if use_gpu else 0,
        },
    }
    if system:
        payload["system"] = system

    resp = requests.post(OLLAMA_URL, json=payload, timeout=300)
    resp.raise_for_status()
    data = resp.json()
    text = data.get("response", "") or ""
    if not text.strip():
        text = (data.get("thinking") or "").strip()
    return text


def analyze_news(news_text: str, stock_name: str) -> str:
    """뉴스 분석 프롬프트"""
    prompt = f"""당신은 한국 주식 투자 분석가입니다.

종목: {stock_name}
관련 뉴스:
{news_text[:3000]}

위 뉴스를 분석하여 다음을 JSON 형식으로 답변:
{{"sentiment": "긍정/부정/중립", "impact": "상/중/하", "summary": "50자 이내 요약", "reason": "분석 근거"}}"""
    return generate(prompt, temperature=0.2)


def analyze_dart(announcement_text: str, stock_name: str) -> str:
    """공시 분석 프롬프트"""
    prompt = f"""당신는 한국 주식 공시 분석가입니다.

종목: {stock_name}
공시 내용:
{announcement_text[:3000]}

이 공시의 투자 관련 중요도를 분석하여 JSON으로 답변:
{{"importance": "대/중/소", "sentiment": "긍정/부정/중립", "key_points": ["핵심 포인트"], "impact": "투자 영향 분석"}}"""
    return generate(prompt, temperature=0.2)


def analyze_financial(financial_data: str, stock_name: str) -> str:
    """재무 분석 프롬프트"""
    prompt = f"""당신은 재무 분석 전문가입니다.

종목: {stock_name}
재무 데이터:
{financial_data[:3000]}

PER, PBR, ROE, 부채비율, 성장성, 건전성을 종합하여 JSON으로 답변:
{{"per_analysis": "...", "pbr_analysis": "...", "roe_analysis": "...", "debt_analysis": "...", "growth_analysis": "...", "overall": "투자 의견: 강매수/매수/관망/매도/강매도", "score": 1~10}}"""
    return generate(prompt, temperature=0.2)


if __name__ == "__main__":
    print("=== Qwen3 8B 테스트 ===")
    result = generate("한국어로 2문장 이내로 자기소개해줘.", temperature=0.5)
    print(result)
