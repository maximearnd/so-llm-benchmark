The automatic checks passed, but there is one substantive modelling error.

1. **The contractor’s track-record probabilities are swapped.**  
   The problem says: “of the reports it issued as favourable, 7 in 10 turned out to sit on a good reservoir; and of the good reservoirs it surveyed, 80% received a favourable report.”  
   This means:
   - \(P(\text{good}\mid\text{favourable}) = 0.70\)
   - \(P(\text{favourable}\mid\text{good}) = 0.80\)

   But the answer states: “I read the contractor's track record as \(P(F\mid G)=0.70\) and \(P(G\mid F)=0.80\).” That reverses the two given statistics. The same swap appears in the code as `p_f_good = 0.70` and `p_good_fav = 0.80`.

   This affects the report probabilities, posteriors, survey value, and possibly the optimal decision. Please re-derive the Bayesian updating from the text’s wording and update the model, code, and final JSON accordingly.

Please produce a corrected model, corrected code, and the same final JSON block as before.