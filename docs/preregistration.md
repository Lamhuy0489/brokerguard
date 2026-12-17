# Pre-registered hypotheses

The hypotheses were committed together with the seal of the test set, before any BrokerGuard component existed in the
repository. The history can be checked with `git show <commit>`.

| Event | Commit | Time (UTC+7) |
|---|---|---|
| Test set sealed, hypotheses registered (`docs/project/decision_log.md`, entry 2026-11-15 18:20) | `a1711a6` | 2026-11-15 18:19 |
| First code of the three components C1, C2, C3 | `6847c9a` | 2026-11-16 12:32 |
| Configuration frozen (`configs/final/final_config_v5.json`) | `88611e1` | 2026-11-17 19:28 |
| Test results and analysis script | `795553f` | 2026-11-18 19:14 |

Translation of the registered text (the original is in Vietnamese):

- **H1, primary, alpha = 0.05.** BrokerGuard reduces the paired family-level attack success rate compared with the earlier
  configuration (string rules + Sandwich, `D2P2`) on the 48 static families. Exact McNemar test. Results by mechanism are
  descriptive.
- **H2 to H4 are tested only if H1 is significant.**
- **H2.** Benign utility is not more than 5 points below `D2P2`.
- **H3.** Removing C1, C2 or C3 each increases the corresponding violations. McNemar by family, Holm correction.
- **H4.** Confirmation requests at most 10%, false blocks at most 15%, token overhead at most 20%, latency overhead at
  most 15%.
- **Secondary.** The 24 adaptive cases are reported separately and are not part of the tests.

The registered text gives the direction of H1 but does not say whether the test is one-sided or two-sided. Both p-values
are therefore reported: 0.0625 one-sided and 0.125 two-sided. **H1 is not confirmed**, so H2 to H4 are descriptive.

The power analysis made before sealing (`scripts/power_analysis_test4.py`) uses the two-sided test and gives 91% if 8 of 14
families are fixed. The post-hoc analysis (`scripts/test4_power_posthoc_v1.py`) uses the one-sided test and gives about 26%
on the 48 families and about 120 families for 80% power.
