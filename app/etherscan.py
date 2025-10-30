import os
import requests
from typing import Optional, Dict, Any

ETHERSCAN_BASE = os.getenv("ETHERSCAN_BASE", "https://api.etherscan.io/api")
ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY")

def get_contract_creation(address: str) -> Optional[str]:
    if not ETHERSCAN_API_KEY:
        return None
    try:
        r = requests.get(ETHERSCAN_BASE, params={
            "module": "contract", "action": "getcontractcreation", "contractaddresses": address,
            "apikey": ETHERSCAN_API_KEY
        }, timeout=20)
        j = r.json()
        if j.get("status") == "1" and j.get("result"):
            # Возвращает список с информацией о транзакции создания
            return j["result"][0].get("txHash")
    except Exception:
        return None
    return None

# Для простоты: получить снапшот холдеров (требуются платные/другие API в большинстве случаев).
# Здесь оставляем заглушку/пример интерфейса.
def get_top_holders_share(address: str) -> Optional[float]:
    return None
