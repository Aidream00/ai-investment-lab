"""
DART OpenAPI 연동 모듈
- corpCode XML은 별도 다운로드 해야 하므로 기본은 corp_code 기반 조회만 제공
- corp_code 모르면 search_corporates()가 전체 corpCode XML을 캐시해 검색한다.
"""
from __future__ import annotations

import json
import os
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import requests

BASE_URL = "https://opendart.fss.or.kr/api"
_CORP_XML = Path(__file__).resolve().parent.parent.parent / "data" / "raw" / "corpCode.xml"
_CORP_CACHE_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "processed" / "corp_index.json"


def _load_env() -> str:
    env_path = Path(__file__).resolve().parent.parent.parent / "config" / ".env"
    key = os.getenv("DART_API_KEY", "")
    if key:
        return key
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("DART_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


DART_API_KEY = _load_env()


def _request(endpoint: str, params: Dict[str, object]) -> Dict[object, object]:
    if not DART_API_KEY:
        return {"error": "DART_API_KEY가 설정되어 있지 않습니다."}
    params["crtfc_key"] = DART_API_KEY
    url = f"{BASE_URL}/{endpoint}.json"
    try:
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if str(data.get("status", "000")) != "000":
            return {"error": data.get("message", "Unknown error"), "status": data.get("status")}
        return data
    except Exception as e:
        return {"error": str(e)}


def get_company_overview(corp_code: str) -> Dict[object, object]:
    return _request("company", {"corp_code": corp_code})


def get_financial_statement(
    corp_code: str,
    bsns_year: str,
    reprt_code: str = "11011",
    fs_div: str = "CFS",
) -> Dict[object, object]:
    return _request("fnlttSinglAcnt", {
        "corp_code": corp_code,
        "bsns_year": bsns_year,
        "reprt_code": reprt_code,
        "fs_div": fs_div,
    })


def get_major_announcements(
    corp_code: str,
    start_date: str,
    end_date: Optional[str] = None,
) -> Dict[object, object]:
    end_date = end_date or datetime.today().strftime("%Y%m%d")
    return _request("list", {
        "corp_code": corp_code,
        "bgn_de": start_date,
        "end_de": end_date,
    })


def get_stock_total(corp_code: str, bsns_year: str) -> Dict[object, object]:
    return _request("stockTotqySttus", {
        "corp_code": corp_code,
        "bsns_year": bsns_year,
    })


def _corp_xml_remote_url() -> str:
    return "https://opendart.fss.or.kr/api/corpCode.xml"


def _download_corp_xml() -> Path:
    """corpCode.xml 다운로드"""
    _CORP_XML.parent.mkdir(parents=True, exist_ok=True)
    if not DART_API_KEY:
        raise RuntimeError("DART_API_KEY가 설정되어 있지 않습니다.")
    r = requests.get(_corp_xml_remote_url(), params={"crtfc_key": DART_API_KEY}, timeout=60)
    r.raise_for_status()
    _CORP_XML.write_bytes(r.content)
    return _CORP_XML


def _parse_corp_xml(xml_path: Path = _CORP_XML) -> List[Dict[str, str]]:
    """corpCode.xml 파싱 -> [{corp_code, corp_name, stock_code}, ...]"""
    if not xml_path.exists():
        return []
    root = ET.fromstring(xml_path.read_bytes())
    out: List[Dict[str, str]] = []
    for item in root.findall("list"):
        out.append({
            "corp_code": (item.findtext("corp_code") or "").strip(),
            "corp_name": (item.findtext("corp_name") or "").strip(),
            "stock_code": (item.findtext("stock_code") or "").strip(),
        })
    return out


def _ensure_corp_xml() -> List[Dict[str, str]]:
    if _CORP_CACHE_PATH.exists():
        try:
            return json.loads(_CORP_CACHE_PATH.read_text())
        except Exception:
            pass
    corps = _parse_corp_xml()
    if not corps:
        _download_corp_xml()
        corps = _parse_corp_xml()
    if corps:
        _CORP_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        _CORP_CACHE_PATH.write_text(json.dumps(corps, ensure_ascii=False))
    return corps


def search_corporates(corp_name: str) -> List[Dict[str, str]]:
    corps = _ensure_corp_xml()
    name = corp_name.strip()
    return [c for c in corps if name in c.get("corp_name", "")]


if __name__ == "__main__":
    print("DART_API_KEY loaded:", bool(DART_API_KEY))
    corps = search_corporates("삼성")
    print("삼성 관련 기업 수:", len(corps))
    for item in corps[:3]:
        print(item)
