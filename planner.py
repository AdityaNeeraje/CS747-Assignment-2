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
            values=self.return_values(policy)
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

    # def return_values_numpy(self, policy):
    #     # n = self.n
    #     # P = np.zeros((n, n))  # Transition matrix under policy
    #     # R = np.zeros(n)       # Reward vector under policy

    #     # for state in range(n):
    #     #     action = policy[state]
    #     #     for next_state, prob, reward in self.transitions[state][action]:
    #     #         P[state, next_state] += prob
    #     #         R[state] += prob * reward

    #     # print(A, R)
    #     # values = np.linalg.solve(A, R)  # Solve exactly

    #     # return values
    #     def matvec(x):
    #         result=np.zeros(self.n)
    #         for state in range(self.n):
    #             action=policy[state]
    #             result[state]=x[state]
    #             for next_state, prob, reward in self.transitions[state][action]:
    #                 result[state]-=self.gamma*prob*x[next_state]
    #         return result
    #     A=LinearOperator((self.n, self.n), matvec=matvec)
    #     b=np.zeros(self.n)
    #     for state in range(self.n):    
    #         action=policy[state]
    #         for next_state, prob, reward in self.transitions[state][action]:
    #             b[state]+=prob*reward
    #     values, info=gmres(A, b, rtol=1e-6)
    #     return values

    def return_values_linear_programming(self, policy):
        model=pl.LpProblem("Policy_Evaluation", pl.LpMinimize)
        values=[pl.LpVariable(f"v_{i}") for i in range(self.n)]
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

    def return_values(self, policy, threshold=1e-8):
        old_values=np.zeros(self.n)
        while True:
            new_values=np.zeros(self.n)
            for state in range(self.n):
                action=policy[state]
                for next_state, prob, reward in self.transitions[state][action]:
                    new_values[state]+=prob*(reward+self.gamma*old_values[next_state])
            if np.max(np.abs(new_values-old_values))<threshold:
                break
            # print(np.max(np.abs(new_values-old_values)))
            old_values=new_values
            # print(old_values)
        return new_values
        
    def hpi(self):
        # https://arxiv.org/pdf/2505.00795, https://github.com/antonio-f/Dynamic-Programming/blob/master/Dynamic-Programming/algorithms.pdf
        old_policy=np.zeros(self.n, dtype=int)
        # old_policy1=np.zeros(self.n, dtype=int)
        counter=0
        # prev_values=-np.inf*np.ones(self.n)
        while True:
            new_policy=np.zeros(self.n, dtype=int)
            # new_policy1=np.zeros(self.n, dtype=int)
            # old_values=values
            # values1=self.return_values(old_policy)
            # values=self.return_values(old_policy)
            # values=self.return_values_numpy(old_policy)
            values=self.return_values_linear_programming(old_policy)
            # values1=self.return_values_linear_programming(old_policy1)
            # print(np.linalg.norm(np.abs(values-values1), np.inf), np.mean(values), np.mean(values1))
            # assert all(prev_values[i]<=values1[i] for i in range(self.n)), (prev_values, values1, old_policy1)
            # prev_mean=values1
            # if np.linalg.norm(np.abs(values-values1), np.inf)>1e-8:
            #     print("Values from LP and iterative policy evaluation differ!")
            #     with open("testing_text.txt", "r") as f:
            #         data=f.readlines()
            #         data=np.array([float(line.split()[0]) for line in data])
            #     print(values1.tolist())
            #     print(values)
            #     print(np.linalg.norm(np.abs(values-data), np.inf))
            #     print(np.linalg.norm(np.abs(values1-data), np.inf))
            #     print(old_policy.tolist())
            #     sys.exit(1)
            # assert all(old_values[i]<=values[i]+1e-6 for i in range(self.n)), (old_values, values, old_policy)
            # old_values=values
            for state in range(self.n):
                value_under_curr_action=values[state]
                curr_action=old_policy[state]
                new_policy[state]=curr_action
                for action in range(self.num_actions):
                    action_value=0
                    for next_state, prob, reward in self.transitions[state][action]:
                        action_value+=prob*(reward+self.gamma*values[next_state])
                    if action!=curr_action and action_value>value_under_curr_action:
                        # print(action_value, values, curr_action)
                        new_policy[state]=action
                        break
            # for state in range(self.n):
            #     value_under_curr_action=values1[state]
            #     curr_action=old_policy1[state]
            #     new_policy1[state]=curr_action
            #     for action in range(self.num_actions):
            #         action_value=0
            #         for next_state, prob, reward in self.transitions[state][action]:
            #             action_value+=prob*(reward+self.gamma*values1[next_state])
            #         if action!=curr_action and action_value>value_under_curr_action:
            #             # print(action_value, values, curr_action)
            #             new_policy1[state]=action
            #             break
            # print(new_policy)
            # print(counter)
            counter+=1
            if all(new_policy==old_policy):
                break
            old_policy=new_policy
            # old_policy1=new_policy1
        # values=self.return_values(new_policy, threshold=1e-12)
        # print(values1, new_policy1)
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
        for state in range(self.n):
            for action in range(self.num_actions): 
                model+=values[state]>=pl.lpSum([prob*(reward+self.gamma*values[next_state]) for next_state, prob, reward in self.transitions[state][action]])
        model+=pl.lpSum(values)
        model.solve(pl.PULP_CBC_CMD(msg=False))
        return [pl.value(var) for var in values], self.retrieve_best_policy([pl.value(var) for var in values])
        
    
mdp=MDP(args.mdp, args.policy, args.algorithm)