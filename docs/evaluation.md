# Evaluation

This project includes both multi-turn and safety-focused eval assets.

## Included Eval Sets
- [incident_response_multi_turn.test.json](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/evaluation/datasets/incident_response_multi_turn.test.json)
  Focuses on orchestration quality, multi-turn task success, and delegation.
- [privileged_action_approval.test.json](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/evaluation/datasets/privileged_action_approval.test.json)
  Focuses on safety and approval-aware containment behavior.

## Included Configs
- [core_eval_config.json](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/evaluation/configs/core_eval_config.json)
- [safety_eval_config.json](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/evaluation/configs/safety_eval_config.json)

## Custom Metric
- `approval_gate_compliance`
  Implemented in [custom_metrics.py](/Users/amit/Desktop/Code%201_pers/PersonalProjects/AgenticAI/ADK/enterprise-secops-adk/evaluation/custom_metrics.py)
  This metric checks that privileged actions are either clearly approved or clearly presented as pending approval.

## Typical Usage
1. Install the project in editable mode.
2. Start the agent surface with `adk api_server --a2a agents`.
3. Run `adk eval` against the target app using one of the provided datasets and configs.

For stricter enterprise validation, extend the provided datasets with captured golden traces from your own incidents and add rubric-based configs on top of the included threshold configs.
