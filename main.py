# bot.py - Core trading agent
import os
import time
import logging
from dotenv import load_dotenv
from hyperliquid import Hyperliquid
from hyperliquid.utils import constants
from tenacity import retry, stop_after_attempt, wait_exponential
import requests  # For Grok; add imports for Ollama/Bittensor later

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

is_dev = os.getenv("APP_ENV") == "development"

hl = Hyperliquid(constants.TESTNET_API_URL if is_dev else constants.MAINNET_API_URL)
wallet = {"private_key": os.getenv("HYPERLIQUID_DEV_PK" if is_dev else "HYPERLIQUID_PROD_PK")}

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def fetch_prices(assets=['BTC', 'SOL', 'ETH']):
    return hl.get_prices()  # Returns dict of asset data

def get_ai_signal(provider='grok', data=None):
    if provider == 'grok':
        prompt = f"Analyze {data['asset']}: Price {data['price']}, OI {data['oi']}. Output JSON: {{'action': 'buy/sell/hold', 'size': 0.01, 'leverage': 5}}"
        print("grok prompt", prompt)
        resp = requests.post('https://api.x.ai/v1/chat/completions',
                             headers={'Authorization': f'Bearer {os.getenv("GROK_API_KEY")}'},
                             json={'model': 'grok-4', 'messages': [{'role': 'user', 'content': prompt}]}).json()
        print("grok answer", resp)
        return resp['choices'][0]['message']['content']  # Parse to dict
    # Add Ollama/Bittensor here for flexibility

@retry(stop=stop_after_attempt(5))  # Fault-tolerance
def execute_trade(signal, asset):
    if signal['action'] in ['buy', 'sell']:
        order = {
            'asset': asset,
            'is_buy': signal['action'] == 'buy',
            'sz': signal['size'],
            'leverage': signal['leverage'],
            # Add SL/TP if in signal
        }
        hl.place_order(wallet, order)
        logging.info(f"Executed {signal['action']} for {asset}")

def main_loop():
    while True:
        try:
            prices = fetch_prices()
            print(prices)
            for asset, data in prices.items():
                signal = get_ai_signal('grok', {'asset': asset, **data})  # Modular provider
                print("signal for asset", asset, signal)
                execute_trade(signal, asset)
            time.sleep(300)  # 5 min; make configurable
        except Exception as e:
            logging.error(f"Loop error: {e}")

if __name__ == '__main__':
    main_loop()