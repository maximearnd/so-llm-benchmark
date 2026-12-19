Checked using my reading of the survey track record: \(P(F\mid G)=0.70\) and \(P(G\mid F)=0.80\). This gives \(P(F)=0.30625\) and \(P(G\mid U)=28/185\).

Stimulation is not worthwhile: \(0.35(450{,}000-100{,}000)=122{,}500<150{,}000\).  
Without a survey, drilling gives \(0.35(1{,}100{,}000)+0.65(-300{,}000)=190{,}000\), versus selling for 120,000.  
After a favourable report, drilling is worth 820,000, versus selling for 300,000.  
After an unfavourable report, drilling is worth about \(-88{,}108\), versus selling for 40,000.  
The survey’s net expected value is \(0.30625(820{,}000)+0.69375(40{,}000)-95{,}000=183{,}875\), which is below 190,000. So the previous conclusion stands.

```json
{
  "objective_value": 190000,
  "objective_label": "maximum expected net monetary value in EUR",
  "decision": {
    "commission_survey": 0,
    "drill_without_survey": 1,
    "drill_if_favourable": 1,
    "drill_if_unfavourable": 0,
    "stimulate_if_poor": 0
  },
  "sense": "max",
  "model_class": "finite-horizon Bayesian decision tree with expected monetary value maximization",
  "assumptions": [
    "My reading of the survey track record is P(favourable report | good reservoir) = 0.70 and P(good reservoir | favourable report) = 0.80, combined with the prior P(good) = 14/40.",
    "The stated well values are gross of drilling cost, so the 400,000 EUR drilling cost is subtracted whenever drilling occurs.",
    "The 150,000 EUR stimulation cost is subtracted only if stimulation is attempted, and success replaces the poor gross value of 100,000 EUR with 450,000 EUR.",
    "All decisions are evaluated by expected net monetary value because Hautval is risk neutral."
  ]
}
```