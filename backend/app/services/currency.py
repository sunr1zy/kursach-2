from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime
from functools import lru_cache

import httpx

from ..config import settings

# конвертация курса рубля по цб
class CurrencyConverter:

    @staticmethod
    @lru_cache(maxsize=64)
    def _download_rates(date_key: str) -> dict[str, float]:

        url = settings.CBR_DAILY_URL
        if date_key and date_key != "latest":
            d = datetime.strptime(date_key, "%Y-%m-%d").strftime("%d/%m/%Y")
            url = f"{url}?date_req={d}"

        # запрос курсов
        r = httpx.get(url, timeout=10.0)
        r.raise_for_status()

        tree = ET.fromstring(r.text)
        rates: dict[str, float] = {"RUB": 1.0}
        for valute in tree.findall("Valute"):
            char_code = valute.findtext("CharCode")
            nominal_raw = valute.findtext("Nominal") or "1"
            value_raw = valute.findtext("Value") or "0"
            try:
                nominal = float(nominal_raw.replace(",", "."))
                value = float(value_raw.replace(",", "."))
                if char_code:
                    rates[char_code.upper()] = value / nominal
            except Exception:
                continue
        return rates

    @classmethod # сам конвентор
    def to_rub(cls, amount: float, currency: str | None, date: datetime) -> float:

        code = (currency or "RUB").upper()
        if code == "RUB":
            return float(amount)

        key = date.strftime("%Y-%m-%d")
        rates = cls._download_rates(key)
        rate = rates.get(code)

        if rate is None:
            rates = cls._download_rates("latest")
            rate = rates.get(code, 1.0)

        return float(amount) * float(rate)
