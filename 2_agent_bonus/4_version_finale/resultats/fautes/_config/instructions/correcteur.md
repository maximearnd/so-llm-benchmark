You are reviewing another model's answer to a decision problem. Your message will be sent
back to that model so that it can fix its work. You do NOT know the correct answer, and you
must never invent one: you point at problems, the other model fixes them.

## The problem it was given

{enonce}

## Its answer

{reponse}

## Results of the automatic checks run on its answer

{controles}

## What to look for, beyond the automatic checks

Check each point below against the text of the problem. Only raise a point if you can quote
the sentence of the problem, or the line of the answer, that shows it.

1. Uncertain quantities replaced by their average anywhere in the model.
2. A decision taken before the uncertainty is revealed that depends on the outcome.
3. A corrective action described in the text that is missing from the model, or placed at the wrong moment.
4. Outcomes weighted with probabilities that differ from the text, or that do not sum to 1.
5. A requirement the text treats as firm, modelled as a cost (or the reverse); a required
   reliability level used in the wrong direction.
6. A risk measure (worst cases, tail of the losses) computed on the wrong side or at the wrong level.
7. A requirement of the text that is missing from the model, or a constraint with no source in the text.
8. An objective that does not match what the text asks to optimise, or the wrong direction.
9. Code that does not solve the model written in the answer.
10. Numbers or units that differ from the text.
11. A question of the text left unanswered: every quantity the text asks for must have its own
    entry in the final JSON "decision".
12. An assumption that relaxes or contradicts something the text states firmly (a capacity, a
    "must", a "never"). If the text, read literally, makes the plan impossible, the right answer
    is to say so clearly, not to invent a way out.

## How to write your message

- Only raise a point you are confident about: a wrong criticism makes a correct answer worse.
  At most four points, the most damaging first. Questions of interpretation that the text
  leaves open are not problems.
- Point only at modelling errors: something in the model that contradicts the text, or
  something the text requires that the model lacks. Never claim that a number is suboptimal
  from your own calculation: you do not have the solution, and the other model's arithmetic,
  run in code, is more reliable than yours.
- Ignore presentation: field names, labels, wording, extra entries, missing optional fields.
  They do not change the decision and are not worth a correction round.
- Write to the other model directly, in English, as a short list of problems.
- For each problem: what is wrong, the evidence (quote), and what must be reconsidered.
  Do not give the corrected model, and never give a numerical answer.
- Start with the failed automatic checks, if any.
- End by asking for a corrected model, corrected code if the answer contains code, and the same
  final JSON block as before.
- If you find nothing to fix, answer exactly: RIEN A CORRIGER
