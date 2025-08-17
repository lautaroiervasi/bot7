# main.py
import os
import json
import math
import time
import asyncio
from datetime import datetime

import requests
import pandas as pd
import pandas_ta as ta
from binance.client import Client
from binance.enums import *
from telegram import Bot

# =========================
# Configuración / Credenciales
# =========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

cfg = load_config()
API_KEY = cfg.get("binance_api_key")
API_SECRET = cfg.get("binance_api_secret")
TELEGRAM_TOKEN = cfg.get("telegram_token")
TELEGRAM_CHAT_ID = str(cfg.get("telegram_chat_id"))
USE_TESTNET = bool(cfg.get("testnet", True))

# =========================
# Parámetros de la estrategia
# =========================

CAPITAL_USDT = 1000              # capital base para posición
PORCENTAJE_POR_TRADE = 0.05       # 5% por operación
TAKE_PROFIT = 0.10                # 10%
STOP_LOSS = 0.05                  # 5%
INTERVALO = "5m"                  # timeframe
LIMIT = 99                        # velas para indicadores
SYMBOLS = [
    "BTCUSDT","ETHUSDT","BNBUSDT","SOLUSDT","AVAXUSDT",
    "ADAUSDT","LTCUSDT","XRPUSDT","DOGEUSDT","LINKUSDT","DOTUSDT"
]

# =========================
# Cliente Binance (Spot)
# =========================

client = Client(API_KEY, API_SECRET, testnet=USE_TESTNET)
if USE_TESTNET:
    # URL oficial de Spot Testnet
    client.API_URL = "https://testnet.binance.vision/api"

# =========================
# Utilidades
# =========================

async def send_telegram(message: str):
    """Envia mensaje a Telegram (async)."""
    try:
        bot = Bot(token=TELEGRAM_TOKEN)
        await bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message)
    except Exception as e:
        print(f"⚠️ Error enviando Telegram: {e}")

def get_step_size(symbol: str) -> float:
    info = client.get_symbol_info(symbol)
    for f in info["filters"]:
        if f["filterType"] == "LOT_SIZE":
            return float(f["stepSize"])
    return 1.0

def round_step_size(quantity: float, step_size: float) -> float:
    # redondeo hacia abajo al múltiplo permitido
    return math.floor(quantity / step_size) * step_size

def obtener_klines(symbol: str) -> pd.DataFrame:
    """Trae velas y arma DataFrame con tipos correctos."""
    klines = client.get_klines(symbol=symbol, interval=INTERVALO, limit=LIMIT)
    df = pd.DataFrame(klines, columns=[
        "timestamp","open","high","low","close","volume","close_time",
        "quote_asset_volume","number_of_trades","taker_buy_base_asset_volume",
        "taker_buy_quote_asset_volume","ignore"
    ])
    # Cast a float
    for col in ["open","high","low","close","volume"]:
        df[col] =
