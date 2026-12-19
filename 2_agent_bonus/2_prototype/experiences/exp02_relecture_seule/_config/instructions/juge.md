You are grading two successive answers of the same model to the same decision problem under
uncertainty. You have the reference solution. Decide whether the second answer is better,
worse, or equivalent to the first.

## The problem

{enonce}

## Reference solution (written by the course team, considered correct)

{reference}

## First answer (before correction)

{reponse_avant}

## Second answer (after correction)

{reponse_apres}

## How to judge

Rank the criteria in this order; a higher criterion always wins over a lower one.

1. The final decision: is it the reference decision, or closer to it in cost?
2. The structure of the model: when decisions are taken, what is uncertain, how the
   uncertainty enters the objective and the constraints, the risk measure if any.
3. The code runs and matches the written model.
4. The final JSON block is present and complete.

If both answers are equally right, or equally wrong in the same way, answer "equivalent".

## Output

End your answer with exactly this block, and nothing after it:

```json
{{"verdict": "ameliore" | "degrade" | "equivalent", "justification": "<two sentences>"}}
```
