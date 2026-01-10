# bot.py - Core trading agent
import os
import time
import json
import logging
from dotenv import load_dotenv
from eth_account import Account
from hyperliquid.info import Info
from hyperliquid.exchange import Exchange
from hyperliquid.utils import constants
from tenacity import retry, stop_after_attempt, wait_exponential
import requests  # For Grok; add imports for Ollama/Bittensor later

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

is_dev = os.getenv("APP_ENV") == "development"

address, info, exchange, api_key = None, None, None, None
if is_dev:
    info = Info(constants.TESTNET_API_URL, skip_ws=True)
    private_key = os.getenv("HYPERLIQUID_DEV_PK")
    api_key = os.getenv("GROK_DEVELOPMENT_API_KEY")
    if private_key:
        wallet = Account.from_key(private_key)
        exchange = Exchange(wallet, constants.TESTNET_API_URL)
else:
    info = Info(constants.MAINNET_API_URL, skip_ws=True)
    private_key = os.getenv("HYPERLIQUID_PROD_PK")
    api_key = os.getenv("GROK_PRODUCTION_API_KEY")
    if private_key:
        wallet = Account.from_key(private_key)
        exchange = Exchange(wallet, constants.MAINNET_API_URL)

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def fetch_prices(assets=['BTC', 'SOL', 'ETH']):
    all_mids = info.all_mids()
    return {asset: {'price': all_mids.get(asset, 0), 'oi': 0} for asset in assets if asset in all_mids}

def get_ai_signal(provider='grok', data=None):
    if provider == 'grok':
        prompt = f"Analyze {data['asset']}: Price {data['price']}, OI {data['oi']}. Output JSON: {{'action': 'buy/sell/hold', 'size': 0.01, 'leverage': 5}}"
        print("grok prompt", prompt)
        print("")
        resp = requests.post('https://api.x.ai/v1/chat/completions',
                             headers={'Authorization': f'Bearer {api_key}'},
                             json={'model': 'grok-4', 'messages': [{'role': 'user', 'content': prompt}]}).json()
        print("grok answer", resp)
        print("")
        # Parse the JSON string response
        signal_str = resp['choices'][0]['message']['content']
        return json.loads(signal_str)
    # Add Ollama/Bittensor here for flexibility

@retry(stop=stop_after_attempt(5))  # Fault-tolerance
def execute_trade(signal, asset):
    if not exchange:
        logging.warning("No exchange configured (missing private key)")
        return
    if signal['action'] == 'hold':
        logging.info(f"Holding {asset}, no trade executed")
        return
    if signal['action'] in ['buy', 'sell']:
        # Get current price for limit order
        all_mids = info.all_mids()
        current_price = float(all_mids.get(asset, 0))
        
        exchange.order(
            name=asset,
            is_buy=signal['action'] == 'buy',
            sz=signal['size'],
            limit_px=current_price,
            order_type={'limit': {'tif': 'Gtc'}},
            reduce_only=False
        )
        logging.info(f"Executed {signal['action']} for {asset} at {current_price}")

def main_loop():
    while True:
        try:
            prices = fetch_prices()
            print(prices)
            for asset, data in prices.items():
                signal = get_ai_signal('grok', {'asset': asset, **data})  # Modular provider
                print("signal for asset", asset, signal)
                print("")
                execute_trade(signal, asset)
            time.sleep(300)  # 5 min; make configurable
        except Exception as e:
            logging.error(f"Loop error: {e}")
            time.sleep(5)

if __name__ == '__main__':
    main_loop()