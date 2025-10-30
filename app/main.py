import argparse
from typing import List, Optional
from .sources.dexscreener import fetch_new_pairs
from .scoring import score_item
from .exports import to_json, to_csv

def scan_once(chains: Optional[str]) -> List:
    chain_list = [c.strip() for c in chains.split(',')] if chains else ["eth","bsc","sol","base"]
    items = fetch_new_pairs(chain_list)
    # скоринг
    for it in items:
        it.score = score_item(it)
    return items

def apply_filters(items, min_liq, min_vol, min_score):
    out = []
    for x in items:
        if min_liq and (x.liquidity_usd or 0) < min_liq: continue
        if min_vol and (x.volume_h24_usd or 0) < min_vol: continue
        if min_score and (x.score or 0) < min_score: continue
        out.append(x)
    return out

def main():
    p = argparse.ArgumentParser(description="New Token Finder & Analyzer")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("scan")
    s.add_argument("--chains", help="eth,bsc,sol,base,...")
    s.add_argument("--min-liquidity", type=float, default=0)
    s.add_argument("--min-volume24h", type=float, default=0)
    s.add_argument("--min-score", type=float, default=0)
    s.add_argument("--out-json")
    s.add_argument("--out-csv")

    w = sub.add_parser("watch")
    w.add_argument("--chains")
    w.add_argument("--interval", type=int, default=300)
    w.add_argument("--min-liquidity", type=float, default=0)
    w.add_argument("--min-volume24h", type=float, default=0)
    w.add_argument("--min-score", type=float, default=0)
    w.add_argument("--out-json")
    w.add_argument("--out-csv")

    args = p.parse_args()

    if args.cmd == "scan":
        items = scan_once(args.chains)
        items = apply_filters(items, args.min_liquidity, args.min_volume24h, args.min_score)
        # вывод в консоль top-10 по score
        items = sorted(items, key=lambda x: (x.score or 0), reverse=True)
        for x in items[:10]:
            print(f"[{x.chain}] {x.token_symbol or x.token_name} — score {x.score:.1f}  liq ${x.liquidity_usd}  vol24h ${x.volume_h24_usd}  link: https://dexscreener.com/{x.chain}/{x.pair_address}")
        if args.out_json: to_json(items, args.out_json)
        if args.out_csv:  to_csv(items, args.out_csv)
    else:
        import time
        seen = set()
        while True:
            try:
                items = scan_once(args.chains)
                items = apply_filters(items, args.min_liquidity, args.min_volume24h, args.min_score)
                new_items = [x for x in items if x.pair_address and x.pair_address not in seen]
                for x in new_items:
                    seen.add(x.pair_address)
                if new_items:
                    new_items = sorted(new_items, key=lambda x: (x.score or 0), reverse=True)
                    print(f"+{len(new_items)} new pairs")
                    if args.out_json: to_json(new_items, args.out_json)
                    if args.out_csv:  to_csv(new_items, args.out_csv)
                    for x in new_items[:10]:
                        print(f"[NEW][{x.chain}] {x.token_symbol or x.token_name} — score {x.score:.1f} liq ${x.liquidity_usd} vol24h ${x.volume_h24_usd}")
                else:
                    print("no new items")
            except KeyboardInterrupt:
                print("Bye!"); break
            except Exception as e:
                print(f"[warn] {e}")
            time.sleep(max(60, args.interval))

if __name__ == "__main__":
    main()
