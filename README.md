# markov

Markov chain text generator and analyzer.

## Usage

```bash
python3 markov.py train corpus.txt -o model.json -n 2
python3 markov.py generate model.json -w 100
python3 markov.py complete model.json "The quick brown" -w 20
python3 markov.py analyze model.json
```

## Features

- Train n-gram Markov chains from text files
- Generate text with configurable length
- Text completion from prompts
- Model analysis (states, entropy, top transitions)
- Configurable chain order (1-5+)
- JSON model format
- Zero dependencies
