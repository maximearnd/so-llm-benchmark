The expected analyses per batch of size \(k\) is \(1+k(1-0.95^k)\). This is minimized at \(k=5\) analyses per sample batch. With 1,000 plots, use 200 batches of 5, giving an expected \(426.2190625\) analyses.

```json
{
  "objective_value": 426.2190625,
  "decision": { "batch_size": 5 },
  "sense": "min",
  "model_class": "integer nonlinear group-testing optimization",
  "assumptions": [
    "Contamination events are independent with probability 0.05 per sample.",
    "A positive batch requires one pooled analysis plus individual analyses of all samples in that batch.",
    "All 1000 samples are divided into equal batches where possible; here batch size 5 divides 1000 exactly.",
    "The objective is expected number of laboratory analyses; the constant 46 EUR per analysis does not affect the optimal batch size."
  ]
}
```