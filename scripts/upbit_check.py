
import os
import requests

UPBIT_TICKER_URL = "https://api.upbit.com/v1/ticker"  # 업비트 공식 REST 현재가 조회
MARKET = os.getenv("MARKET", "KRW-BTC")  # 기본: BTC/KRW

def get_price(market: str) -> float:
    """
    업비트 현재가 조회
    """
    resp = requests.get(UPBIT_TICKER_URL, params={"markets": market}, timeout=5)
    resp.raise_for_status()
    data = resp.json()[0]
    return float(data["trade_price"])

def send_telegram(message: str):
    token = os.getenv("TELEGRAM_TOKEN")
    chat_id = os.getenv("CHAT_ID")
    if not token or not chat_id:
        print("텔레그램 환경변수(TELEGRAM_TOKEN, CHAT_ID)가 설정되지 않음. 메시지:", message)
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        resp = requests.post(
            url,
            json={"chat_id": chat_id, "text": message},
            timeout=5,
        )
        resp.raise_for_status()
    except Exception as e:
        print("텔레그램 전송 실패:", e, "메시지:", message)

def main():
    # 1. 현재가 조회
    try:
        price = get_price(MARKET)
    except Exception as e:
        print("업비트 시세 조회 실패:", e)
        return

    print(f"[{MARKET}] 현재가: {price:,.0f} KRW")

    # 2. 알림 조건 (예시)
    alert_threshold = float(os.getenv("ALERT_PRICE", "100000000"))  # 기본: 1억

    if price >= alert_threshold:
        msg = (
            f"🚨 {MARKET} 가격 알림\n"
            f"현재가: {price:,.0f} KRW\n"
            f"기준가 {alert_threshold:,.0f} KRW 이상 도달"
        )
        send_telegram(msg)
    else:
        print(f"알림 조건 미충족: 현재가 {price:,.0f} < 기준가 {alert_threshold:,.0f}")

if __name__ == "__main__":
    main()
