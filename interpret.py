# import sys
# import argparse
# import pulp as pl
# import numpy as np
# from collections import defaultdict

# parser=argparse.ArgumentParser()
# NUM_CARDS=13

# parser.add_argument('--encoder_output', type=str, default="")
# parser.add_argument('--planner_output', type=str, default="")
# parser.add_argument('--testcase', default="")

# def gray_code_on_the_fly():
#     K=NUM_CARDS
#     M=3
#     state = [0] * K
#     direction = [1] * K
#     place_values = [M ** (K - 1 - i) for i in range(K)]
    
#     number = 0  
    
#     yield (state[:], number, -1, 0, -1)
    
#     while True:
#         for i in range(K):
#             new_val = state[i] + direction[i]
#             if 0 <= new_val < M:
#                 old_val = state[i]
#                 state[i] = new_val
                
#                 number += (new_val - old_val) * place_values[i]
                
#                 yield (state[:], number, old_val, new_val, i)
#                 break
#             else:
#                 direction[i] *= -1
#         else:
#             return

# args=parser.parse_args()
# class Decoder():
#     def __init__(self, testcase, encoder_output):
#         self.threshold=0
#         self.bonus_val=0
#         self.bonus_seq=()
#         self.hands = []
#         self.dictionary_of_states_to_numbers=defaultdict(int)
#         self.parse_game_config(testcase)
#         self.learn_dict()
#         self.parse_value_policy(encoder_output)

#     def parse_game_config(self, testcase, generate_all=False):
#         with open(testcase, 'r') as f:
#             lines = f.readlines()
#         lines=[line for line in lines if line.strip()]
#         self.threshold=int(lines[1].strip())
#         self.bonus_val=int(lines[2].strip())
#         self.bonus_seq=tuple(int(x) for x in lines[3].strip().split())
#         self.hands=[line.split() for line in lines[5:]]
#         if generate_all:
#             self.hands=[]
#             self.cards = [f"{val}{suit}" for val in range(1, 14) for suit in ['H', 'D']]
#             for i in range(1, 2**26):
#                 hand = []
#                 val=0
#                 for j in range(26):
#                     if (i >> j) & 1:
#                         hand.append(self.cards[j])
#                         val+= (j//2)+1
#                 if val < self.threshold:
#                     self.hands.append(hand)

#     def learn_dict(self):
#         self.num_actions=15
#         self.dictionary_of_states_to_numbers[0]=-1
#         counter=1
#         val=0
#         for new_state, number, old_val, new_val, changed_index in gray_code_on_the_fly():
#             val+=new_val*(changed_index+1)
#             val-=old_val*(changed_index+1)
#             if val>=self.threshold:
#                 continue
#             self.dictionary_of_states_to_numbers[counter]=(new_state, number)
#             counter+=1     

#     def parse_value_policy(self, encoder_output):
#         with open(encoder_output, 'r') as f:
#             lines = f.readlines()
#         lines=[line for line in lines if line.strip()][4:-2]
#         self.n=len(lines)
#         # self.values={}
#         # self.policy={}
#         for i in range(self.n):
#             l=lines[i].split()
#             print(self.dictionary_of_states_to_numbers[int(l[1].strip())], l[2], self.dictionary_of_states_to_numbers[int(l[3].strip())], l[4], l[5])
#             # self.values[self.dictionary_of_states_to_numbers[i]]=float(l[0].strip())
#             # self.policy[self.dictionary_of_states_to_numbers[i]]=int(l[1].strip())
#         # print(self.policy)

# Decoder(args.testcase, args.encoder_output)

# import sys
# import argparse
# import pulp as pl
# import numpy as np
# from collections import defaultdict

# def gray_code_on_the_fly():
#     K=13
#     M=3
#     state = [0] * K
#     direction = [1] * K
#     place_values = [M ** (K - 1 - i) for i in range(K)]
    
#     number = 0  
    
#     yield (state[:], number, -1, 0, -1)
    
#     while True:
#         for i in range(K):
#             new_val = state[i] + direction[i]
#             if 0 <= new_val < M:
#                 old_val = state[i]
#                 state[i] = new_val
                
#                 number += (new_val - old_val) * place_values[i]
                
#                 yield (state[:], number, old_val, new_val, i)
#                 break
#             else:
#                 direction[i] *= -1
#         else:
#             return

# class Decoder():
#     def __init__(self, testcase, encoder_output):
#         self.threshold=0
#         self.bonus_val=0
#         self.bonus_seq=()
#         self.hands = []
#         self.dictionary_of_states_to_numbers=defaultdict(int)
#         self.parse_game_config(testcase)
#         self.learn_dict()
#         self.parse_value_policy(encoder_output)

#     def parse_game_config(self, testcase, generate_all=False):
#         with open(testcase, 'r') as f:
#             lines = f.readlines()
#         lines=[line for line in lines if line.strip()]
#         self.threshold=int(lines[1].strip())
#         self.bonus_val=int(lines[2].strip())
#         self.bonus_seq=tuple(int(x) for x in lines[3].strip().split())
#         self.hands=[line.split() for line in lines[5:]]
#         if generate_all:
#             self.hands=[]
#             self.cards = [f"{val}{suit}" for val in range(1, NUM_CARDS+1) for suit in ['H', 'D']]
#             for i in range(1, 2**(2*NUM_CARDS)):
#                 hand = []
#                 val=0
#                 for j in range(2*NUM_CARDS):
#                     if (i >> j) & 1:
#                         hand.append(self.cards[j])
#                         val+= (j//2)+1
#                 if val < self.threshold:
#                     self.hands.append(hand)

#     def learn_dict(self):
#         self.num_actions=2+NUM_CARDS
#         self.dictionary_of_states_to_numbers[0]=-1
#         counter=1
#         val=0
#         for new_state, number, old_val, new_val, changed_index in gray_code_on_the_fly():
#             val+=new_val*(changed_index+1)
#             val-=old_val*(changed_index+1)
#             if val>=self.threshold:
#                 continue
#             self.dictionary_of_states_to_numbers[counter]=(new_state, number)
#             counter+=1     

#     def parse_value_policy(self, encoder_output):
#         with open(encoder_output, 'r') as f:
#             lines = f.readlines()
#         lines=[line for line in lines if line.strip()]
#         self.n=len(lines)
#         # self.values={}
#         # self.policy={}
#         for i in range(self.n):
#             l=lines[i].split()
#             print(i, self.dictionary_of_states_to_numbers[i], l)
#             # self.values[self.dictionary_of_states_to_numbers[i]]=float(l[0].strip())
#             # self.policy[self.dictionary_of_states_to_numbers[i]]=int(l[1].strip())
#         # print(self.policy)

# Decoder(args.testcase, args.planner_output)

import sys
import argparse
import pulp as pl
import numpy as np
from collections import defaultdict

with open("decoder_output.txt", "r") as f:
    lines = f.readlines()

def func(x):
    if x==0:
        return 0
    elif x==27:
        return 14
    elif x<14:
        return x
    else:
        return x-13
mapping = [[0]*28 for _ in range(27)]
for line in lines:
    vals=line.split()
    value=min([14]+[int(c[:-1]) for c in vals[:-2]])
    mapping[value][func(int(vals[-1]))]+=1

mapping=mapping[:13]
import matplotlib.pyplot as plt
x, y = np.meshgrid(np.arange(len(mapping[1])), np.arange(len(mapping)))
sizes = (np.array(mapping)>0).flatten() * 10
colors = np.array(mapping).flatten()
scatter = plt.scatter(y, x, s=sizes, c=colors, cmap='viridis', alpha=1)
plt.xlabel('Min of cards currently in hand')
plt.ylabel('Action taken')
for row in mapping:
    print(row)
plt.plot()
plt.savefig("interpret_output.png")
