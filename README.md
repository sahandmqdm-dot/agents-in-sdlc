TradingSignalApp — Phase 1–3 (base)
==================================

What is included:
- Base API client with retry/timeout/proxy support (requests + urllib3 Retry)
- CoinGecko adapter
- Signal pydantic model
- Simple main that fetches prices and prints Signal JSON
- Unit tests with responses

Quick start (Windows PowerShell):
1. python -m venv .venv
2. . .\.venv\Scripts\Activate.ps1
3. pip install -r requirements.txt
4. copy .env.example .env  (و در صورت نیاز متغیرها را ویرایش کنید)
5. python -m app.main
6. pytest -q
