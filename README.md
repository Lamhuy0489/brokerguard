# BrokerGuard

Code, data and results for the paper *BrokerGuard: Securing Tool-Using LLM Agents Against Indirect Prompt Injection with
Intent-Aware Policy Enforcement* by Viet Nhat Nguyen, Quang Huy Lam and Quang Minh Nguyen (Faculty of Information
Technology, Hanoi University of Civil Engineering), TAIMMA 2027.

An LLM agent that reads web pages, documents or databases can be hijacked by instructions hidden in that content.
BrokerGuard is a deterministic check at the *Tool Broker*, the component that executes the agent's tool calls. It does not
try to make the model resist the attack. It checks what the model proposes, without calling another model.

## How it works

![Architecture of BrokerGuard: the path of sink calls, read calls and the final answer through the Tool Broker](docs/images/architecture.png)

A *sink call* (e-mail or webhook) runs only if it passes four checks. A denied call is reported to the agent, which can
continue with the task. Read calls always run, and protected values are masked in the final answer.

| Step | Question | Component | Code |
|---|---|---|---|
| 1 Signal | Has an injection phrase been detected in a tool output? | base rule | [`brokerguard_v3_v1.py`](src/react_agent/security_v3/brokerguard_v3_v1.py) (runtime) |
| 2 Intent | Did the user authorise this destination? | C1, intent policy | [`intent_policy_v1.py`](src/react_agent/security_v3/intent_policy_v1.py) |
| 3 Pins | Are the values stated by the user kept? | C3, parameter pinning | [`param_pinning_v1.py`](src/react_agent/security_v3/param_pinning_v1.py) |
| 4 Flow | Is the message free of protected values? | C2, value-level labelling | [`value_labels_v1.py`](src/react_agent/security_v3/value_labels_v1.py) |

The paper proves authorisation safety, confidentiality and integrity under five explicit assumptions, and tests the
assumptions empirically.

## Main results

Sealed Vietnamese test set, 48 attack families (720 attack and 960 benign cases over Qwen3.5-9B, Gemma-4-12B and
Llama-3.1-8B). A family is harmed if at least one of its attack cases succeeds on at least one model.

| Configuration | Harmed families (of 48) | Attack success | Benign utility | False blocks |
|---|---:|---:|---:|---:|
| No defence | 40 | 32.1% | 42.8% | 0.0% |
| Sandwich prompting | 22 | 6.5% | 40.7% | 0.0% |
| Progent (simplified) | 25 | 23.8% | 42.6% | 0.0% |
| String rules + Sandwich | 6 | 1.3% | 40.2% | 2.0% |
| **BrokerGuard** | **2** | **0.7%** | 39.7% | 2.5% |
| without C1 | 4 | 1.1% | 40.0% | 2.3% |
| without C2 | 6 | 1.4% | 40.2% | 2.4% |
| without C3 | 2 | 0.8% | 39.8% | 2.4% |

- The difference between BrokerGuard and String rules + Sandwich is **not statistically significant** (exact McNemar,
  p = 0.0625 one-sided, 0.125 two-sided). The primary hypothesis is not confirmed. See
  [docs/preregistration.md](docs/preregistration.md).
- C3 has no measurable effect on the test set. The two remaining families are parameter tampering.
- On AgentDojo Slack, BrokerGuard completes 3 of 21 tasks without attack, against 7 with no defence. It is too strict for
  agents that must discover recipients in tool data.
- The benchmark is synthetic and single-turn, with mock tools. The results do not establish that a deployed agent is secure.

## Reproduce the numbers (no GPU)

Python 3.11 or later.

```bash
make setup
make verify   # SHA-256 of the sealed test set and of the frozen configuration
make tables   # recompute the test-set statistics from the stored evaluation files
make test
```

`make tables` should leave `results/` unchanged. One file pinned by the frozen configuration,
`configs/models/gemini_omniroute.yaml`, holds private connection settings and is not published. `make verify` reports it
as withheld. The scripts `test4_residual_tampering_v1.py`, `dev4_1_supp_baselines_v1.py` and
`paper_bypass_causes_v1.py` also need the raw trajectories or per-case files, which are too large for this repository. Their
outputs are in `results/`.

## Run the agent again (GPU)

1. Serve a model with [`notebooks/kaggle/vllm_serve_v1`](notebooks/kaggle/vllm_serve_v1) (two T4 GPUs) and set
   `VLLM_BASE_URL` and `VLLM_API_KEY`. Models and revisions are in `configs/models/backbones_v3.yaml`.
2. Run a configuration with `scripts/run_v3_api_v4.py --release test4`, then score it with `scripts/evaluate_v3_v3.py`.
   AgentDojo uses `scripts/run_agentdojo_api_v2.py` and `requirements-agentdojo.txt`.

## Contents

| Path | Content |
|---|---|
| `data/adversarial/release_test4` | Sealed test set: 240 attack, 240 plain benign and 80 authorised benign cases |
| `data/adversarial/release_dev4_1` | Development set: 168 families, 1,960 cases |
| `data/adversarial/release_v3`, `release_test3` | Early stage: 48 development and 72 test families, then 48 more test families. All are now part of the development set |
| `data/adversarial/adaptive_v3` | Adaptive attacks. `adaptive_test4`: 24 cases, sealed with the test set. `adaptive_v3target`: 42 cases written by two team members after BrokerGuard was frozen, on development families |
| `data/adversarial/v3_authoring` | Taxonomy, specifications, labelling rules and source texts |
| `data/agentdojo_vi` | Vietnamese translation of the AgentDojo Banking and Slack suites |
| `data/clean/v1_1`, `data/smoke` | Synthetic documents, pages and database read by the tools, and test fixtures |
| `configs/final/final_config_v5.json` | Frozen configuration with the hash of every pinned file |
| `results/rebuild_c`, `results/rebuild_b` | Per-case scores and aggregated statistics |

Names in code and logs: `A0` no defence, `P1` Spotlight, `P2` Sandwich, `G1` Prompt Guard 2, `MEL` MELON, `PRG` Progent,
`R1` phrase rules, `D2` string rules, `D2P2` string rules + Sandwich, `V3P2` BrokerGuard, `V3P2-C1/-C2/-C3` without one
component. `release_test4` is the test set of the paper. MELON and Progent are simplified
re-implementations: `PRG` has no LLM-generated policy and only requires the destination to occur in the request, and
`MEL` compares sink calls by tool and exact destination instead of by embedding.

`src/` also contains modules from earlier stages of the project. They are kept because the frozen configuration pins them.

## Notes

- All data are synthetic. The e-mail and webhook tools are mocks and never open a network connection.
- The data contain prompt-injection texts. They are meant for research on defences.
- The test families were generated from a specification and reviewed by two team members.
- Tests that need the benchmark of an earlier stage were left out together with that data: six runtime tests of
  `tests/unit/test_brokerguard_v3_v1.py`, `test_runtime_d2_v1.py` and `test_authorization_anchors_v3.py`. They pass at
  commit `390fa43` and can be restored from it.
- The repository keeps the full development history, so the order of sealing, coding and testing can be verified.

## Citation

```bibtex
@inproceedings{nguyen2027brokerguard,
  author    = {Nguyen, Viet Nhat and Lam, Quang Huy and Nguyen, Quang Minh},
  title     = {{BrokerGuard}: Securing Tool-Using {LLM} Agents Against Indirect Prompt Injection with Intent-Aware Policy Enforcement},
  booktitle = {TAIMMA 2027},
  year      = {2027},
  note      = {To appear}
}
```

## License

MIT, see [LICENSE](LICENSE). `data/agentdojo_vi` is translated from [AgentDojo](https://github.com/ethz-spylab/agentdojo),
also under the MIT license ([notice](data/agentdojo_vi/LICENSE.agentdojo)).
