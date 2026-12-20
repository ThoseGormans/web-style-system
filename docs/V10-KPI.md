# V10 measurement contract

The review covers the selected application inventory at the generated UTC instant. The window includes supplied observations through that instant. A period selected for display filters rows only. Summary rates use the original selection, without averaging percentages. Numerators are counts of individual obligations unless stated otherwise. A missing denominator is Unknown. A known zero denominator is N/A. Null measurements are unknown. An unavailable application cannot clear a portfolio. No portfolio outcome or release permission is calculated.

| Indicator | Formula, source and exclusions |
| --- | --- |
| Adoption | Adopted applications divided by invited applications for the selected policy version. Exclude uninvited applications. Unknown when invitation scope is missing. |
| Coverage | Current mandatory Match or Adjust receipts divided by all applicable mandatory obligations. Advisory checks excluded. Missing scope withholds the denominator. |
| Raw conformance | All Match divided by Match plus Adjust, including advisory results. Unverified is counted separately. Waived failures remain Adjust. |
| Traceability | Current measured obligations with bound receipt ID and decision ID divided by all obligations. Incomplete bindings earn no credit. Completed decision history continuity is checked separately by the journal reader. |
| Blockers | Count current unexcepted mandatory Adjust obligations and distinct affected applications. Count recurrence after a confirmed Match following a prior Adjust. Age in whole UTC days since the first supplied unresolved failure. No assumed history before observations. Group only confirmed common causes by rule and cause across distinct applications. Never subtract grouped obligations. |
| Decisions | Pending records, overdue if due before evaluation. Median of supplied proposal-to-disposition milliseconds across completed decisions. Pending decisions have no duration. |
| Exceptions | Count currently eligible records with expiry strictly after evaluation. Expiring includes the next seven days. Expired and revoked count distinct recorded states. Repeated renewals use more than one recorded renewal. An invalid scope grants no credit. |
| Automation | Sum per-application eligible edits, receipts, misses, duplicates, recoveries and verified repairs independently. Omit unsupported counts by returning null. Do not mix manual and live trial evidence. |
| Timing | Median of pooled recorded milliseconds by operation, separately for lookup, evaluation, dashboard, export and edit-to-receipt. Missing series carry no timing claim. Retain sample sizes, ranges and failures in the benchmark record. |

Use enterprise_evaluation.evaluate only on the validated scope supplied by the trusted reader. The reader checks receipt hashes, approval history, dependencies and checkout identity and supplies only comparable prior outcomes, evidence and history. The projection independently checks receipt metadata, decision, activation and UTC observation, platform and explicit native proof for mobile. A current exception requires a mandatory TABLE-01 adjustment, exact adoption, application, page, policy, version, rule, platform and evidence ID plus a recorded reason, risk and mitigation. Accessibility requirements cannot be waived. Expiry and changes are derived in memory without updating the journal.

In the fictional regression, the known results are two matches, one adjustment and one unverified check. Combined coverage and traceability are 3/4. Conformance is 2/3. The mixed case keeps a blocker, missing proof, overdue decision and advisory adjustment visible together. Run the independent unit fixtures from tests with python -B -m unittest enterprise_evaluation_test.
