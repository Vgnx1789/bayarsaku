# BayarSaku — pay with any Solana token, priced in rupiah

**The problem.** In Indonesia, prices live in rupiah and small merchants (warung, kopi stalls, pulsa counters) will never quote in crypto. Meanwhile customers increasingly hold Solana tokens — SOL from an airdrop, BONK from a meme run, USDC from a payout — that they cannot spend anywhere. Converting means an exchange account, fees, and a 30-minute detour for a Rp25.000 lunch.

**BayarSaku closes that gap in one screen.** The merchant types the rupiah price, exactly like always. The customer pastes their wallet address (read-only — no connection, no private key) and BayarSaku reads their real on-chain balances, values every token in rupiah with live CoinGecko prices, and answers in plain language:

> **Pay 726,062.8689 BONK for the Rp25.000 bill.** That leaves you 8,346,946,028,529 BONK. ✓ Mint authority is renounced and the 24h move is calm. Safe to pay.

Then it generates a **Solana Pay QR** for that exact amount in that exact token, payable to the merchant's wallet. The merchant can choose to receive USDC or SOL on the invoice side; the customer can pay in whatever they already hold.

Built during the CoinGecko **Long Tail hackathon** (Consumer Apps track), December 2026.

![BayarSaku demo flow](screenshots/02-demo-flow.png)

## How it works

1. **Merchant** enters the item, the IDR price, and their Solana wallet. BayarSaku quotes the USDC/SOL equivalent at the live CoinGecko rate (60-second quote window) and renders a Solana Pay QR.
2. **Customer** pastes a wallet address. BayarSaku reads SOL + SPL balances from Solana mainnet RPC (`getBalance`, `getTokenAccountsByOwner`), prices each mint in IDR via CoinGecko, and marks which tokens cover the bill.
3. **Safety check before quoting:** for the chosen token, BayarSaku reads mint & freeze authority on-chain (`getAccountInfo`) plus the 24h price move, and warns in plain language if the creator can still mint, can freeze accounts, or the token just crashed.
4. **Pay:** a Solana Pay transfer-request URL + QR for the exact token amount. The customer's own wallet confirms and signs; BayarSaku never holds funds and never sees a key.

## How CoinGecko API is used

CoinGecko data is the product, not decoration — every number on screen comes from it:

- `GET /simple/price?ids=solana,usd-coin&vs_currencies=idr,usd&include_24hr_change=true` — live IDR rates for the invoice quote, the header ticker, and SOL holdings valuation.
- `GET /simple/token_price/solana?contract_addresses=<mint>&vs_currencies=idr&include_24hr_change=true` — IDR price + 24h change for every SPL token in the customer's wallet. This is what turns "8.3 trillion BONK" into "Rp287 miliar, and your lunch costs 726,062 of them."
- Tokens with no CoinGecko price are shown honestly as unusable for payment — never priced with invented numbers.

The app works against the public API out of the box. With a hackathon **Analyst key** it automatically switches to `pro-api.coingecko.com` (higher limits, onchain endpoints) — see Setup. Prices are attributed in the footer per CoinGecko's attribution guide.

## How Solana is used

- **On-chain balances:** SOL and SPL token accounts read live from mainnet RPC — the holdings list is the customer's real wallet, not a demo fixture.
- **Mint safety:** mint/freeze authority read from the mint account before any quote is issued.
- **Solana Pay:** both QR codes are standard Solana Pay transfer requests (`solana:<recipient>?amount=…&spl-token=…&label=BayarSaku&message=…`), scannable by Phantom, Solflare, Backpack, etc.

## Run it

No build step, no dependencies to install.

```bash
# Option A — any static host / GitHub Pages
# just serve this folder; index.html calls CoinGecko + Solana RPC directly.

# Option B — local dev server (also proxies APIs, keeps an Analyst key server-side)
COINGECKO_API_KEY=your_key python3 serve.py
# open http://localhost:8931/?cg=/cg&rpc=/rpc
# add &demo=1 to auto-run the full flow with a busy public wallet
```

### Configuration

| Variable | Where | Purpose |
|---|---|---|
| `COINGECKO_API_KEY` | env for `serve.py` | Analyst/Pro key; proxied server-side, never shipped to the browser |
| `SOLANA_RPC_URL` | env for `serve.py` | Custom RPC (default: public mainnet-beta) |
| `localStorage.cg_api_key` | browser | Optional client-side Analyst key for static hosting |

See `.env.example`. **Never commit a real key.**

## Screenshots

| Invoice (merchant) | Full demo flow (customer pays in BONK) |
|---|---|
| ![Invoice](screenshots/01-invoice.png) | ![Demo flow](screenshots/02-demo-flow.png) |

## Why this wins the "would someone use it next week" test

- **Specific user, daily problem:** Indonesian small merchants + the millions of Indonesians holding small Solana balances they can't spend.
- **Zero crypto literacy required:** the merchant sees rupiah; the customer sees one sentence and a QR. The hard data work (per-mint IDR pricing, authority checks, volatility) stays in the code.
- **Honest by design:** unpriced tokens are refused, risky tokens are flagged before payment, quotes expire in 60 seconds. No fabricated numbers anywhere.

## Roadmap

- Jupiter swap-to-USDC settlement so merchants always receive stablecoins even when customers pay in memecoins.
- CoinGecko onchain pool liquidity check (Analyst endpoint) added to the safety verdict.
- Printable QR stand for warung counters + transaction history for the merchant.

## License

MIT
