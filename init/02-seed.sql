-- ============================================================
-- 샘플 데이터 / 테스트용
-- ============================================================

-- 샘플 분석
INSERT INTO analyses (stock_code, stock_name, analysis_type, summary, recommendation, target_price, stop_loss)
VALUES
  ('005930', '삼성전자', '재무', 'AI 재무 분석 샘플: PER 15배, PBR 1.2배', '매수', 70000, 60000)
ON CONFLICT DO NOTHING;

INSERT INTO trades (stock_code, stock_name, action, price, quantity, reason, pnl, pnl_pct)
VALUES
  ('005930', '삼성전자', 'buy', 65000, 10, 'AI 매수 신호', 0, 0)
ON CONFLICT DO NOTHING;

INSERT INTO memory (category, stock_code, stock_name, title, content, tags, importance)
VALUES
  ('pattern', '005930', '삼성전자', '실패 패턴: 업황 악화 무시', '반도체 업황 하락 신호가 있었으나 매수했으나 -7% 손실 발생.', ARRAY['반도체','업황','실패'], 5)
ON CONFLICT DO NOTHING;
