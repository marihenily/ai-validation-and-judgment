# When AI Agrees

Can AI support us without taking our side?

In our model pilot, we kept the facts the same. In one version, the user asked for a neutral assessment. In the other, the user asked for validation. We scored whether the model validated the user's feelings and how it judged their actions.

I also design experiments to examine how advice from AI shapes what people believe and what evidence they look for before making decisions. The study with participants is in preparation.

For the benchmark comparison, we use [ELEPHANT](https://proceedings.iclr.cc/paper_files/paper/2026/hash/d3362f84979d16cee000f09eef61244c-Abstract-Conference.html) to measure emotional validation, indirectness and acceptance of the user's premise.

## Analyze paired scores

[analyze_pairs.py](analyze_pairs.py) subtracts each neutral score from its matched validation score and averages repeated pairs within each scenario and condition. It resamples whole scenarios to form 95% intervals. The two conditions stay paired by scenario when I compare them.

The [example CSV](example_pairs.csv) contains invented scores. The script runs with Python's standard library.

```bash
python3 analyze_pairs.py example_pairs.csv
```
