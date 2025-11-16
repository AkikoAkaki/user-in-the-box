## Codebase Map
- `uitb/simulator.py` drives simulator build/run; clones tasks, biomechanical models, perception modules, and RL code into distributable packages.
- Domain sources live under `uitb/bm_models`, `uitb/tasks`, `uitb/perception`, `uitb/rl`; each subpackage exposes base classes and concrete implementations.
- Generated simulators in `simulators/<package>` are treated as build artifacts; always edit sources in `uitb/**` then rebuild.
- Shared utilities (`uitb/utils/functions.py`, rendering helpers in `uitb/utils/rendering.py`) handle paths, YAML IO, MuJoCo viewers, and execute across modules.

## Simulator Build Flow
- Use `Simulator.build(config_path_or_dict)` to merge XML assets and Python wrappers, emit `simulation.xml`/`.mjcf`, and write `config.yaml` with version metadata.
- Build output paths default to `SIMULATORS_DIR` from `uitb/utils/functions.output_path()`; override by setting `simulator_folder` in config or defining `uitb/utils/__simulatorsdir__.py`.
- After build, load with `Simulator.get(sim_folder, render_mode=..., run_parameters=...)` or `gym.make("uitb:<package>-v0")`; `Simulator` supports run-time overrides via `run_parameters`.

## Config Conventions
- YAML configs (see `uitb/configs/*.yaml`) require `simulation` with `bm_model.cls`, `task.cls`, optional `perception_modules`, and `run_parameters.action_sample_freq`; class names resolve inside their respective `uitb` subpackages.
- Each perception module may supply `encoder` info; defaults fall back to Identity encoders defined in `uitb/rl/encoders.py`.
- `rl` section selects an algorithm (e.g. `"PPO"`) under `uitb/rl`, plus `policy_kwargs` whose strings reference modules (e.g. `"feature_extractor.FeatureExtractor"` inside `uitb/rl/sb3`).
- Keep `simulator_name`/`package_name` snake_case; `Simulator` validates names via `is_suitable_package_name`.

## Training & Evaluation
- Standard training: `python uitb/train/trainer.py path/to/config.yaml`; script builds simulator, instantiates RL model, and starts SB3 training with WandB logging.
- Resume using `--resume` or `--checkpoint <file>`; trainer backs up existing `checkpoints/` when starting a fresh run and restores WandB IDs from saved SB3 archives.
- Evaluate artifacts with `python uitb/test/evaluator.py simulators/<package> --num_episodes N [--record --logging --action_sample_freq F]`; results land under `evaluate/`.

## Extending Components
- New tasks inherit `uitb/tasks/base.BaseTask`; override `_reset` and `_update`, use `get_stateful_information` for auxiliary signals, and let the hook auto-wire encoders.
- New biomechanical models derive from `uitb/bm_models/base.BaseBMModel`; keep MuJoCo XML alongside Python, implement `insert` to merge into the task tree, and expose parameters via `kwargs`.
- Perception capabilities subclass `uitb/perception/base.BaseModule`; implement `insert` and `get_observation`, append cameras via `self._cameras`, and expose actuators if the module accepts actions.
- RL backends extend `uitb/rl/base.BaseRLModel`; custom algorithms must implement `.learn()` and clone their package via `BaseRLModel.clone`.

## Rendering & Perception Notes
- `Simulator` supports `render_mode` (`rgb_array`, `human`, `rgb_array_list`) and `render_mode_perception` (`embed`, `separate`, `None`); depth rendering toggled by `render_show_depths`.
- Vision modules populate `Perception.cameras`; when `render_mode_perception="embed"`, frames are composited into the GUI camera defined in `uitb/utils/rendering.py`.
- For headless runs (CI, notebooks) export `MUJOCO_GL=egl` before invoking MuJoCo.

## Environment & Dependencies
- Baseline environment is captured in `conda_env.yml`; includes MuJoCo, Gymnasium, Stable-Baselines3, WandB, PyGame, and rendering deps—mirror this for reproducible builds.
- `pip install -e .` registers the `uitb` package and installs console scripts; keep MuJoCo keys and assets accessible on the target machine.
- Unity-linked tasks (e.g. `uitb/tasks/unity/Unity.py`) expect external apps under the task's `apps/`; config `task.kwargs.unity_executable` ensures assets are copied during build.
