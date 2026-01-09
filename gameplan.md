# Crypto Trading Bot

There are various goals for this personal project of mine:

1. First DeFi project
- I'm most interested in creating a real project integrated
with the DeFi community.

2. Make money
- Although this project isn't totally about the money, it really if it's not a profitable implementation, I'll have to
shut it down.

3. Flexibility
- This project will have a few phases. Starting out, the core product, a single api, and hyperliquid integration will be enough for me. Later on, more apis, different trading models, personal dashboards, performance tracking, and more will be added.

## Phase 1

Create the core product. 

Using hyperliquid's sdk for trading and a grok api service will be enough to start. Deployment on legal country servers will also be important.

Grok was also a successful future perps trader in a study done by Alpha Arena via this same method: https://finance.yahoo.com/news/6-ai-models-trading-10k-130601853.html, so we'll be using it as the first decision-making service.

## Phase 2

Modularize. The app should be built flexibly to accomodate other apis and models in the future. 

Phase 2 will comprise of giving differnt decision-making services a turn at the wheel: grok, deepseek, local trained model via ollama+hugging-face, and even one of bittensor's own decentralized models via its subnet 80.

## Phase 3

Create an entire app around the core product.

That is, registry of actions and performance via a database, a framework to serve http and a frontend for visualizing the performance on.