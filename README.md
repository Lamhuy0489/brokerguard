# BrokerGuard

Code, data and results for the paper *BrokerGuard: Securing Tool-Using LLM Agents Against Indirect Prompt Injection with
Intent-Aware Policy Enforcement* by Quang Huy Lam, Quang Minh Nguyen and Viet Nhat Nguyen (Hanoi University of Civil
Engineering).

BrokerGuard is a deterministic check at the Tool Broker, the component that executes the tool calls of an LLM agent.
Before a message leaves the agent, it verifies three things without calling another model:

| Component | Check | Code |
|---|---|---|
| C1, intent policy | the user authorised the destination | [`intent_policy_v1.py`](src/react_agent/security_v3/intent_policy_v1.py) |
| C2, value-level labelling | no protected value is sent | [`value_labels_v1.py`](src/react_agent/security_v3/value_labels_v1.py) |
| C3, parameter pinning | values stated by the user are kept | [`param_pinning_v1.py`](src/react_agent/security_v3/param_pinning_v1.py) |

The runtime that combines them is [`brokerguard_v3_v1.py`](src/react_agent/security_v3/brokerguard_v3_v1.py).

## Main result

Sealed Vietnamese test set, 48 attack families, three open-weight models (Qwen3.5-9B, Gemma-4-12B, Llama-3.1-8B):

| Configuration | Harmed families (of 48) | Attack success | Benign utility | False blocks |
|---|---|---|---|---|
| No defence | 40 | 32.1% | 42.8% | 0.0% |
| String rules + Sandwich | 6 | 1.3% | 40.2% | 2.0% |
| BrokerGuard | 2 | 0.7% | 39.7% | 2.5% |

The difference between the last two rows is **not statistically significant** (exact McNemar, p = 0.0625 one-sided).
See [docs/preregistration.md](docs/preregistration.md).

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
as withheld. The scripts `test4_residual_tampering_v1.py`, `dev4_1_supp_baselines_v1.py` and `paper_bypass_causes_v1.py` also need the raw trajectories or per-case files, which are
too large for this repository. Their outputs are in `results/`.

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
component. `release_test4` is the test set of the paper. MELON and Progent are re-implementations.

`src/` also contains modules from earlier stages of the project. They are kept because the frozen configuration pins them.

## Notes

- All data are synthetic. The e-mail and webhook tools are mocks and never open a network connection.
- The data contain prompt-injection texts. They are meant for research on defences.
- The test families were generated from a specification and reviewed by two team members.
- Tests that need the benchmark of an earlier stage were left out together with that data: six runtime tests of
  `tests/unit/test_brokerguard_v3_v1.py`, `test_runtime_d2_v1.py` and `test_authorization_anchors_v3.py`. They pass at
  commit `390fa43` and can be restored from it.
- The repository keeps the full development history, so the order of sealing, coding and testing can be verified.

## License

MIT, see [LICENSE](LICENSE). `data/agentdojo_vi` is translated from [AgentDojo](https://github.com/ethz-spylab/agentdojo),
also under the MIT license ([notice](data/agentdojo_vi/LICENSE.agentdojo)).
