#!/usr/bin/env python3
"""markov - Markov chain text generator. Zero deps."""
import sys, random, collections

def build_chain(text, order=2):
    words = text.split()
    chain = collections.defaultdict(list)
    for i in range(len(words) - order):
        key = tuple(words[i:i+order])
        chain[key].append(words[i+order])
    return chain

def generate(chain, length=50, order=2):
    key = random.choice(list(chain.keys()))
    result = list(key)
    for _ in range(length - order):
        key = tuple(result[-order:])
        if key not in chain: key = random.choice(list(chain.keys()))
        result.append(random.choice(chain[key]))
    return " ".join(result)

def main():
    import argparse
    p = argparse.ArgumentParser(description="Markov chain text generator")
    p.add_argument("file", help="Input text file")
    p.add_argument("-n", "--words", type=int, default=50)
    p.add_argument("-o", "--order", type=int, default=2)
    p.add_argument("-c", "--count", type=int, default=1, help="Number of outputs")
    args = p.parse_args()
    text = open(args.file).read()
    chain = build_chain(text, args.order)
    for i in range(args.count):
        if args.count > 1: print(f"--- {i+1} ---")
        print(generate(chain, args.words, args.order))

if __name__ == "__main__":
    main()
