import sys
import argparse
import pulp as pl
import numpy as np
from collections import defaultdict
# from scipy.sparse.linalg import LinearOperator, gmres

parser=argparse.ArgumentParser()

parser.add_argument('--mdp', type=str)
parser.add_argument('--algorithm', type=str, default="lp")
parser.add_argument('--policy', type=str, default="")
args=parser.parse_args()

class MDP:
    def __init__(self, file, policy_file, algorithm="lp"):
        self.n=0
        self.num_actions=0
        self.transitions = [] 
        self.parse_mdp(file)
        if not policy_file:
            if algorithm=="hpi":
                self.optimal_value, self.optimal_policy = self.hpi()
            else:
                self.optimal_value, self.optimal_policy = self.lp()
            for i in range(self.n):
                print(f"{self.optimal_value[i]:.8f} {self.optimal_policy[i]}")
        else:
            policy=self.read_policy(policy_file)
            values=self.return_values_linear_programming(policy)
            for i in range(self.n):
                print(f"{values[i]:.8f} {policy[i]}")

    def parse_mdp(self, file):
        with open(file, 'r') as f:
            lines = f.readlines()
        lines=[line for line in lines if line.strip()]
        self.n=int(lines[0].split()[-1].strip())
        self.num_actions=int(lines[1].split()[-1].strip())
        self.end_states = [int(val.strip()) for val in lines[2].split()[1:]]
        self.transitions = [defaultdict(list) for _ in range(self.n)]
        for line in lines[3:-2]:
            l=line.split()
            start=int(l[1].strip())
            action=int(l[2].strip())
            end=int(l[3].strip())
            reward=float(l[4].strip())
            prob=float(l[5].strip())
            self.transitions[start][action].append((end, prob, reward))    
        self.mdptype=lines[-2].split()[-1].strip()
        self.gamma=float(lines[-1].split()[-1].strip())
    
    def read_policy(self, policy_file):
        with open(policy_file, 'r') as f:
            lines = f.readlines()
        return [int(line.strip()) for line in lines]

    def return_values_linear_programming(self, policy, old_values=None):
        model=pl.LpProblem("Policy_Evaluation", pl.LpMinimize)
        values=[pl.LpVariable(f"v_{i}") for i in range(self.n)]
        if old_values is not None:
            for i in range(self.n):
                model+=values[i]>=old_values[i]
        for state in range(self.n):
            action=policy[state]
            if state in self.end_states:
                model+=values[state]==0
                continue
            model+=values[state]==pl.lpSum([prob*(reward+self.gamma*values[next_state]) for next_state, prob, reward in self.transitions[state][action]])
        model+=pl.lpSum(values)
        model.solve(pl.PULP_CBC_CMD(msg=False))
        # print("Done")
        return [pl.value(var) for var in values]

    def return_values(self, policy, given_old_values, gamma, threshold=1e-8):
        old_values=given_old_values
        while True:
            new_values=np.zeros(self.n)
            for state in range(self.n):
                action=policy[state]
                for next_state, prob, reward in self.transitions[state][action]:
                    new_values[state]+=prob*(reward+gamma*old_values[next_state])
            if np.max(np.abs(new_values-old_values))<threshold:
                break
            # print(np.max(np.abs(new_values-old_values)))
            old_values=new_values
            # print(old_values)
        return new_values
        
    def hpi(self):
        # https://arxiv.org/pdf/2505.00795, https://github.com/antonio-f/Dynamic-Programming/blob/master/Dynamic-Programming/algorithms.pdf
        old_policy=np.zeros(self.n, dtype=int)
        counter=0
        values=np.zeros(self.n)
        # gamma=self.gamma if self.gamma<1 else 1-1e-8
        gamma=self.gamma
        while True:
            new_policy=np.zeros(self.n, dtype=int)
            values=self.return_values(old_policy, values, gamma)
            for state in range(self.n):
                value_under_curr_action=values[state]
                curr_action=old_policy[state]
                new_policy[state]=curr_action
                for action in range(self.num_actions):
                    action_value=0
                    for next_state, prob, reward in self.transitions[state][action]:
                        action_value+=prob*(reward+gamma*values[next_state])
                    if action!=curr_action and action_value>value_under_curr_action:
                        # print(action_value, values, curr_action)
                        new_policy[state]=action
                        break
            counter+=1
            if all(new_policy==old_policy):
                break
            old_policy=new_policy
        values=self.return_values(new_policy, values, self.gamma)
        return (values, new_policy)
    
    def retrieve_best_policy(self, values):
        policy=np.zeros(self.n, dtype=int)
        for state in range(self.n):
            best_action=0
            best_value=-float('inf')
            for action in range(self.num_actions):
                action_value=0
                for next_state, prob, reward in self.transitions[state][action]:
                    action_value+=prob*(reward+self.gamma*values[next_state])
                if action_value>best_value:
                    best_value=action_value
                    best_action=action
            policy[state]=best_action
        return policy
    
    def lp(self):
        model=pl.LpProblem("MDP", pl.LpMinimize)
        values=[pl.LpVariable(f"v_{i}") for i in range(self.n)]
        gamma=self.gamma if self.gamma<1 else 1-1e-8
        # gamma=self.gamma
        for state in range(self.n):
            for action in range(self.num_actions): 
                model+=values[state]>=pl.lpSum([prob*(reward+gamma*values[next_state]) for next_state, prob, reward in self.transitions[state][action]])
            if state in self.end_states:
                model+=values[state]==0
        model+=pl.lpSum(values)
        model.solve(pl.PULP_CBC_CMD(msg=False))
        optimal_policy=self.retrieve_best_policy([pl.value(var) for var in values])
        return self.return_values_linear_programming(optimal_policy), optimal_policy
        
    
mdp=MDP(args.mdp, args.policy, args.algorithm)