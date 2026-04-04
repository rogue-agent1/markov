#!/usr/bin/env python3
"""markov - Markov chain text generator and analyzer.

Train on text, generate new text, analyze transition probabilities. Zero deps.
"""

import argparse
import json
import os
import random
import re
import sys
from collections import defaultdict


def tokenize(text):
    return re.findall(r'\S+', text)


def build_chain(tokens, order=2):
    chain = defaultdict(lambda: defaultdict(int))
    for i in range(len(tokens) - order):
        key = tuple(tokens[i:i + order])
        nxt = tokens[i + order]
        chain[key][nxt] += 1
    return chain


def normalize(chain):
    prob = {}
    for key, nexts in chain.items():
        total = sum(nexts.values())
        prob[key] = {w: c / total for w, c in nexts.items()}
    return prob


def pick(dist):
    r = random.random()
    cumul = 0
    for word, prob in dist.items():
        cumul += prob
        if r <= cumul:
            return word
    return list(dist.keys())[-1]


def cmd_train(args):
    text = open(args.file).read()
    tokens = tokenize(text)
    order = args.order or 2
    chain = build_chain(tokens, order)

    # Serialize: convert tuple keys to strings
    data = {"order": order, "chain": {}}
    for key, nexts in chain.items():
        k = " ".join(key)
        data["chain"][k] = dict(nexts)

    out = args.output or "model.json"
    with open(out, "w") as f:
        json.dump(data, f)
    print(f"Trained: {len(tokens)} tokens, {len(chain)} states → {out}")


def cmd_generate(args):
    data = json.load(open(args.model))
    order = data["order"]
    chain = {}
    for k, nexts in data["chain"].items():
        key = tuple(k.split(" ", order - 1))
        chain[key] = nexts

    # Pick random start
    starts = [k for k in chain if k[0][0].isupper()]
    if not starts:
        starts = list(chain.keys())
    state = list(random.choice(starts))

    words = list(state)
    n = args.words or 100
    for _ in range(n):
        key = tuple(state[-order:])
        if key not in chain:
            break
        nxt = pick(chain[key])
        words.append(nxt)
        state.append(nxt)

    text = " ".join(words)
    # Break into sentences
    text = re.sub(r'([.!?])\s', r'\1\n', text)
    print(text)


def cmd_analyze(args):
    data = json.load(open(args.model))
    chain = data["chain"]
    order = data["order"]

    total_states = len(chain)
    total_transitions = sum(len(v) for v in chain.values())
    avg_choices = total_transitions / total_states if total_states else 0

    # Most common transitions
    all_trans = []
    for key, nexts in chain.items():
        total = sum(nexts.values())
        for word, count in nexts.items():
            all_trans.append((count / total, count, key, word))
    all_trans.sort(reverse=True)

    print(f"  Order: {order}")
    print(f"  States: {total_states}")
    print(f"  Transitions: {total_transitions}")
    print(f"  Avg choices/state: {avg_choices:.1f}")

    # Entropy estimate
    import math
    entropy = 0
    for key, nexts in chain.items():
        total = sum(nexts.values())
        for count in nexts.values():
            p = count / total
            if p > 0:
                entropy -= p * math.log2(p)
    entropy /= total_states if total_states else 1
    print(f"  Avg entropy: {entropy:.2f} bits/state")

    print(f"\n  Top transitions:")
    for prob, count, key, word in all_trans[:10]:
        print(f"    {key} → {word} ({prob:.0%}, {count}x)")


def cmd_complete(args):
    data = json.load(open(args.model))
    order = data["order"]
    chain = {}
    for k, nexts in data["chain"].items():
        key = tuple(k.split(" ", order - 1))
        chain[key] = nexts

    prompt = tokenize(args.text)
    if len(prompt) < order:
        print("Prompt too short for model order")
        sys.exit(1)

    state = prompt[:]
    words = prompt[:]
    n = args.words or 20
    for _ in range(n):
        key = tuple(state[-order:])
        if key not in chain:
            break
        nxt = pick(chain[key])
        words.append(nxt)
        state.append(nxt)

    print(" ".join(words))


def main():
    p = argparse.ArgumentParser(description="Markov chain text generator")
    sub = p.add_subparsers(dest="cmd")

    tp = sub.add_parser("train", help="Train model from text file")
    tp.add_argument("file")
    tp.add_argument("-o", "--output", default="model.json")
    tp.add_argument("-n", "--order", type=int, default=2)

    gp = sub.add_parser("generate", help="Generate text")
    gp.add_argument("model")
    gp.add_argument("-w", "--words", type=int, default=100)

    ap = sub.add_parser("analyze", help="Analyze model statistics")
    ap.add_argument("model")

    cp = sub.add_parser("complete", help="Complete a text prompt")
    cp.add_argument("model")
    cp.add_argument("text")
    cp.add_argument("-w", "--words", type=int, default=20)

    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        sys.exit(1)
    {"train": cmd_train, "generate": cmd_generate, "analyze": cmd_analyze, "complete": cmd_complete}[args.cmd](args)


if __name__ == "__main__":
    main()
