"""
train_rl_agent.py
Trains a reinforcement learning agent to optimize job scheduling in an ETL DAG.
Agent learns:
- Retry timings
- Node preference
- Load balancing

Algorithm: Proximal Policy Optimization (PPO)

Author: Praneet Patnaik
"""

import os
import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.env_checker import check_env
from gymnasium import spaces  # This is the missing import
import random
import mlflow

# Directory to save models
MODEL_DIR = "ml/models/"
os.makedirs(MODEL_DIR, exist_ok=True)

class ETLSchedulingEnv(gym.Env):
    """
    Custom Environment for RL-based ETL job scheduling.
    State = [task health, retry count, latency, resource usage]
    Action = [0: retry now, 1: delay, 2: reassign node]
    Reward = high throughput, low retries, minimal delay
    """
    def __init__(self):
        super().__init__()

        # Define the action and observation space
        self.observation_space = spaces.Box(low=0, high=1, shape=(4,), dtype=np.float32)
        self.action_space = spaces.Discrete(3)  # 3 possible actions
        self.state = self._generate_state()  # Initial state
        self.step_count = 0

    def _generate_state(self):
        # State is a random array: [task health, retry count, latency, resource load]
        return np.array([
            random.uniform(0, 1),  # task health score
            random.uniform(0, 1),  # retry pressure
            random.uniform(0, 1),  # latency
            random.uniform(0, 1),  # resource load
        ], dtype=np.float32)

    def step(self, action):
        self.step_count += 1
        reward = 0.0  # Initialize as float

        # Simulate outcomes
        if action == 0:  # Retry now
            reward = -self.state[1]  # penalize if retry pressure is high
        elif action == 1:  # Delay
            reward = -self.state[2]  # penalize based on latency
        elif action == 2:  # Reassign
            reward = 1 - self.state[3]  # reward if low load

        self.state = self._generate_state()
        done = self.step_count >= 50  # Check if episode is done
        truncated = False  # Not using a time limit, so it's always False

        # Ensure the reward is a float
        reward = float(reward)

        # Return all five values: obs, reward, terminated, truncated, info
        return self.state, reward, done, truncated, {}



    def reset(self, seed=None):
        """Reset the environment to its initial state.
        The 'seed' parameter is added for compatibility with Stable-Baselines3.
        """
        self.step_count = 0
        self.state = self._generate_state()

         # The info parameter can be an empty dictionary, but it must be returned.
        return self.state, {}  # Returning both observation and an empty info dictionary


    def render(self, mode='human'):
        """Render the current state."""
        print(f"Current State: {self.state}")


def train_rl_scheduler():
    # Initialize custom environment
    env = ETLSchedulingEnv()
    
    # Validate environment
    check_env(env, warn=True)

    # MLflow tracking setup (optional)
    mlflow.set_tracking_uri("http://127.0.0.1:5000")  # MLflow server URL
    mlflow.set_experiment("ETL_RL_Training")

    with mlflow.start_run(run_name="etl_rl_scheduler_run"):
        # Define and train the model
        model = PPO("MlpPolicy", env, verbose=1)
        model.learn(total_timesteps=10000)

        # Save the model
        model_path = os.path.join(MODEL_DIR, "ppo_etl_scheduler.zip")
        model.save(model_path)

        # Log model artifact to MLflow
        mlflow.log_artifact(model_path)
        
        print(f"✅ RL Scheduler saved to: {model_path}")


if __name__ == "__main__":
    train_rl_scheduler()
