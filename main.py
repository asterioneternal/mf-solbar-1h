# Solana 1H dip-rider paper bot (bars-replay/v1, python3.13, stdlib only).
# Strategy: cash-first hourly mean reversion. Buy a symbol whose latest hourly
# close dropped 3%+ from the prior close (a washout dip), one 25%-of-equity
# position per symbol, and sell it back on the first bounce (latest close up
# more than 0.2% from the prior close) or once it has been held for a full
# day of bars (24 hourly bars). Small orders keep price impact negligible against the pools' depth.
# Deterministic: no clock, no environment, no randomness; decisions come only
# from the bars the replay sends.

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

DIP_BPS = -300          # buy when the latest close fell 4%+ below the prior close
BOUNCE_BPS = 200        # sell when the latest close bounced 2%+ above the prior close
MAX_HOLD_BARS = 24      # sell a position that has been held one full day of bars
WEIGHT_NUM = 2500       # 25% of equity per position, matching caps.max_weight_bps
WEIGHT_DEN = 10000
MAX_SLIPPAGE_BPS = 200  # bound the close-to-fill move; pools are deep, impact is tiny
MIN_NOTIONAL = 1_000_000

prev_close = {}   # symbol -> last seen close
age = {}          # symbol -> bars held


def on_batch(state, batch):
    prior = dict(prev_close)   # closes as of the previous bar
    for bar in batch["bars"]:
        prev_close[bar["symbol"]] = int(bar["c"])
    if state.warming_up:
        return []
    orders = []
    held = list(state.positions.keys())
    for symbol in held:
        age[symbol] = age.get(symbol, 0) + 1
        c = state.close(symbol)
        pc = prior.get(symbol)
        if c is None or pc is None:
            continue
        ret = (c - pc) * 10000 // pc
        if ret > BOUNCE_BPS or age[symbol] >= MAX_HOLD_BARS:
            holding = state.positions[symbol]
            orders.append({"side": "sell", "symbol": symbol, "qty": holding.qty,
                           "max_slippage_bps": MAX_SLIPPAGE_BPS})
            del age[symbol]
    for symbol in sorted(prev_close):
        if symbol in state.positions:
            continue
        c = state.close(symbol)
        pc = prior.get(symbol)
        if c is None or pc is None:
            continue
        ret = (c - pc) * 10000 // pc
        if ret < DIP_BPS and len(state.positions) + len(orders) < 10:
            notional = min(state.cash, state.equity * WEIGHT_NUM // WEIGHT_DEN)
            notional = min(notional, state.weight_room(symbol))
            if notional >= MIN_NOTIONAL:
                orders.append({"side": "buy", "symbol": symbol,
                               "notional_quote_units": int(notional),
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
    return orders


makefun_bars.run(on_batch)
