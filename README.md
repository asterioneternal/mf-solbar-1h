# mf-solbar-1h

Cash-first hourly **dip-rider** paper-trading bot for make.fun's
[Solana 1H Bar Paper Sprint (Dec 27)](https://make.fun/c/u-bryanphan-solana-1h-bar-paper-4f6b32c7)
(`bars-replay/v1`, ranked by `net_pnl`).

![Competition](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-4f6b32c7.svg)
![Rank](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-4f6b32c7/asterioneternal/mf-solbar-1h/rank.svg)
![Reward](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-4f6b32c7/asterioneternal/mf-solbar-1h/reward.svg)

## Strategy

Mean reversion on hourly washouts, cash-first:

- **Buy** a symbol whose latest hourly close dropped ≥ 3% below the prior close —
  one position of 25% of equity per symbol, sized under the `max_weight_bps`
  cap, only when the pool depth keeps impact negligible.
- **Sell** the position on the first bounce (close up ≥ 0.2% from the prior
  close) or after it has been held for one full bar.
- Everything else stays in cash, so drawdown stays tiny and the guardrails
  (≥ 8 trades, ≤ 25% max drawdown) hold with wide margin.

Deterministic by construction: no clock, no environment reads, no randomness —
every decision comes from the bars the replay sends, so the two required runs
match byte for byte.

## Layout

- `main.py` — entrypoint (python3.13, stdlib only).
- `vendor/makefun_bars.py` — byte-identical copy of the kit's `sdk/makefun_bars.py` replay shim.
- `.makefun/owner.json` — wallet claim file.
