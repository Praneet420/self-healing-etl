# """
# scheduler_agent.py
# Proximal Policy Optimization (PPO) based reinforcement learning agent for optimizing
# ETL job scheduling, retry logic, and resource allocation in the pipeline.

# Author: Praneet Patnaik
# SRH Hochschule Heidelberg
# """

# import gym
# import numpy as np
# import logging
# from stable_baselines3 import PPO
# from stable_baselines3.common.env_checker import check_env
# from gym import spaces
# import random

# logger = logging.getLogger("RLScheduler")
# logging.basicConfig(level=logging.INFO)

# # Define dummy environment representing ETL execution conditions
# class ETLJobSchedulingEnv(gym.Env):
#     """
#     Custom OpenAI Gym Environment for ETL job execution logic.
#     State includes:
#     - Task health (success/failure)
#     - Queue length
#     - CPU/RAM utilization
#     """
#     def __init__(self):
#         super(ETLJobSchedulingEnv, self).__init__()
#         self.action_space = spaces.Discrete(3)  # 0: Retry, 1: Skip, 2: Prioritize
#         self.observation_space = spaces.Box(low=0, high=1, shape=(4,), dtype=np.float32)
#         self.state = None
#         self.reset()

#     def reset(self):
#         self.state = np.array([
#             random.random(),  # task health
#             random.random(),  # queue congestion
#             random.random(),  # CPU usage
#             random.random()   # RAM usage
#         ])
#         return self.state

#     def step(self, action):
#         """
#         Reward logic:
#         - Favor fewer retries
#         - Penalize resource overuse
#         - Encourage short queue clearance
#         """
#         task_health, queue, cpu, ram = self.state
#         done = True

#         if action == 0:  # Retry
#             reward = 1.0 if task_health < 0.3 else -0.5
#         elif action == 1:  # Skip
#             reward = 0.5 if queue > 0.6 else -1.0
#         else:  # Prioritize
#             reward = 1.0 - (cpu + ram) / 2

#         info = {}
#         return self.reset(), reward, done, info

# # Train or load PPO agent
# def get_trained_agent(model_path="ml/train_rl_agent.zip"):
#     env = ETLJobSchedulingEnv()
#     try:
#         model = PPO.load(model_path)
#         logger.info("✅ PPO model loaded from disk.")
#     except:
#         logger.info("🎓 Training new PPO model...")
#         check_env(env)
#         model = PPO("MlpPolicy", env, verbose=0)
#         model.learn(total_timesteps=2000)
#         model.save(model_path)
#         logger.info("💾 PPO model trained and saved.")
#     return model, env

# def schedule_etl_jobs():
#     """
#     Called by orchestrator to execute RL job prioritization logic.
#     """
#     logger.info("🤖 Scheduling jobs using PPO-based RL agent...")
#     model, env = get_trained_agent()
#     obs = env.reset()
#     action, _states = model.predict(obs)
#     logger.info(f"🧠 RL agent action taken: {['Retry', 'Skip', 'Prioritize'][action]}")
#     return action










"""
scheduler_agent.py
Proximal Policy Optimization (PPO) based reinforcement-learning agent for
optimising ETL job scheduling, retry logic, and resource allocation.

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import os
import logging
import random
from pathlib import Path

# ⇢ classic Gym works fine; if you later upgrade to Gymnasium it still imports as `gym`
import gym
from gym import spaces
import numpy as np
from stable_baselines3 import PPO

logger = logging.getLogger("RLScheduler")
logging.basicConfig(level=logging.INFO)

# ─────────────────────────────────────────────────────────── environment


class ETLJobSchedulingEnv(gym.Env):  # noqa: D101 – short docstring is fine
    """
    Custom OpenAI-Gym environment that mimics basic ETL runtime signals.

    State vector  = [task-health, queue-pressure, CPU%, RAM%]  ∈ [0,1]⁴  
    Action space  = 0 retry | 1 skip | 2 prioritise  
    Reward logic  = favour successful throughput + low resource burn
    """

    def __init__(self):
        super().__init__()
        self.action_space = spaces.Discrete(3)
        self.observation_space = spaces.Box(low=0.0, high=1.0, shape=(4,), dtype=np.float32)
        self.state: np.ndarray | None = None
        self.reset(seed=0)

    # Gym ≤0.26 signature ────────────────────────────────────────────────
    def reset(self, *, seed: int | None = None, options: dict | None = None):  # type: ignore[override]
        super().reset(seed=seed)
        self.state = np.array(
            [
                random.random(),  # task health
                random.random(),  # queue pressure
                random.random(),  # CPU usage
                random.random(),  # RAM usage
            ],
            dtype=np.float32,
        )
        return self.state, {}

    def step(self, action):  # type: ignore[override]
        assert self.state is not None, "call reset() before step()"

        task_health, queue, cpu, ram = self.state
        # ── reward function
        if action == 0:  # Retry now
            reward = 1.0 if task_health < 0.30 else -0.50
        elif action == 1:  # Skip / delay
            reward = 0.50 if queue > 0.60 else -1.00
        else:  # Prioritise resources
            reward = 1.0 - (cpu + ram) / 2.0

        terminated = False          # one-shot environment
        truncated = True            # end of episode
        info = {}

        # regenerate next random state
        self.state = np.array(
            [random.random(), random.random(), random.random(), random.random()],
            dtype=np.float32,
        )
        return self.state, float(reward), terminated, truncated, info

    def render(self):  # noqa: D401
        print(f"[ENV] state={self.state}")


# ─────────────────────────────────────────────────────────── RL helper

MODEL_PATH = Path("ml/models/ppo_scheduler.zip")


def get_trained_agent(model_path: Path = MODEL_PATH):
    """Load an existing PPO agent or train a small one on the fly."""
    env = ETLJobSchedulingEnv()

    # Optional env-sanity check – works for both Gym & Gymnasium
    try:
        import shimmy  # noqa: F401 – import only
    except ImportError:
        logger.warning("shimmy missing – installing for you (one-off) …")
        import subprocess, sys  # noqa: E401

        subprocess.check_call([sys.executable, "-m", "pip", "install", "shimmy>=0.2.1"])
        logger.info("shimmy installed – continue training.")


    if model_path.exists():
        model = PPO.load(model_path)
        logger.info("✅ PPO scheduler loaded from %s", model_path)
    else:
        logger.info("🎓 Training new PPO scheduler (~2 k steps)…")
        model = PPO("MlpPolicy", env, verbose=0)
        model.learn(total_timesteps=2_000)
        model_path.parent.mkdir(parents=True, exist_ok=True)
        model.save(model_path)
        logger.info("💾 PPO scheduler saved to %s", model_path)

    return model, env


def schedule_etl_jobs() -> int:
    """
    Main entry-point used by the orchestrator / demo script.

    Returns the integer action (0, 1, 2) picked by the RL agent.
    """
    model, env = get_trained_agent()
    obs, _ = env.reset()
    action, _ = model.predict(obs)
    logger.info("🧠 RL agent picked action %d", action)
    return int(action)
