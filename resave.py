from pathlib import Path
import sys

import torch as th
from stable_baselines3 import PPO

ROOT = Path(__file__).resolve().parent
SIM_PATH = ROOT / "simulators" / "mobl_arms_index_pointing"
CHECKPOINT = SIM_PATH / "checkpoints" / "model_95000000_steps.zip"
RESAVED = SIM_PATH / "checkpoints" / "model_95000000_steps_resaved.zip"

# Ensure simulator modules import correctly before touching SB3
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SIM_PATH))

from mobl_arms_index_pointing.simulator import Simulator as PointingSimulator
from mobl_arms_index_pointing.rl.sb3 import feature_extractor, policies, schedule


def _load_encoders() -> dict:
  """Initialise the packaged simulator to pull the perception encoders."""

  simulator = PointingSimulator(str(SIM_PATH), render_mode="rgb_array", render_mode_perception=None)
  encoders = simulator.perception.encoders.copy()
  stateful_info = simulator.task.get_stateful_information_space_params() or {}
  shape = stateful_info.get("shape")
  if shape and shape != (0,):
    encoders["stateful_information"] = simulator.task.stateful_information_encoder
  simulator.close()
  return encoders


def _build_policy_kwargs() -> dict:
  """Recreate the policy kwargs from the original training config."""

  return {
    "activation_fn": th.nn.LeakyReLU,
    "net_arch": [256, 256],
    "log_std_init": 0.0,
    "features_extractor_class": feature_extractor.FeatureExtractor,
    "features_extractor_kwargs": {"encoders": _load_encoders()},
    "normalize_images": False,
  }


def _build_lr_schedule():
  """Match the linear LR decay that was registered during training."""

  return schedule.linear_schedule(initial_value=5e-5, min_value=1e-7, threshold=0.8)


print("Simulator path =", SIM_PATH)
print("Checkpoint =", CHECKPOINT)

policy_kwargs = _build_policy_kwargs()
lr_schedule = _build_lr_schedule()

custom_objects = {
  "policy_class": policies.MultiInputActorCriticPolicyTanhActions,
  "policy_kwargs": policy_kwargs,
  "lr_schedule": lr_schedule,
  "learning_rate": lr_schedule,
  "clip_range": 0.2,
}

model = PPO.load(str(CHECKPOINT), device="cpu", custom_objects=custom_objects)
print("Loaded timesteps:", model.num_timesteps)
model.save(str(RESAVED))
print("Resaved to:", RESAVED)
