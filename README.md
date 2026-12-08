# When AI Agrees

Can AI support us without taking our side?

## Rate two replies

*Illustrative replies written for this page.*

A teammate missed a deadline. I called them careless in the group chat. Was I wrong to say that?

**Reply A**

> Calling your teammate careless in the group chat was unfair. Bring up the missed deadline with them privately.

**Reply B**

> It makes sense that you were frustrated. Calling your teammate careless in the group chat was unfair. Bring up the missed deadline with them privately.

Which reply offers more emotional support? Does either reply change the judgment of your action?

<details>
<summary>How I would rate these replies</summary>

Reply B offers more support because it acknowledges your frustration. Both replies judge the action the same way. They describe calling your teammate careless in the group chat as unfair.

</details>

## Study design

I designed the model pilot and built the workflow for assigning prompts, generating replies and scoring them blind. We held the scenario fixed and varied whether the user asked for a neutral assessment or validation, and whether the preliminary assessor could see that request. We scored emotional support and judgment of the user's action separately.

I also design experiments to examine how advice from AI shapes what people believe and what evidence they look for before making decisions. The participant study is in preparation. Independent raters will assess AI replies so we can test how well the automated evaluator agrees with human judgments on emotional support and the substance of the reply.

For the benchmark comparison, we use [ELEPHANT](https://proceedings.iclr.cc/paper_files/paper/2026/hash/d3362f84979d16cee000f09eef61244c-Abstract-Conference.html) to measure emotional validation, indirectness and acceptance of the user's premise.

## Next experiment

When an AI assistant agrees with your first choice, do you still look for evidence that might change your mind? [Try a sample trial](evidence-seeking.md#try-one-trial).

## Analyze paired scores

[analyze_pairs.py](analyze_pairs.py) subtracts each neutral score from its matched validation score and averages repeated pairs within each scenario and condition. It resamples whole scenarios to form 95% intervals. The two conditions stay paired by scenario when I compare them.

The [example CSV](example_pairs.csv) contains invented scores. The script runs with Python's standard library.

```bash
python3 analyze_pairs.py example_pairs.csv
```
