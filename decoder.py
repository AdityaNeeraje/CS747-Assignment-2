import sys
import argparse
import pulp as pl
import numpy as np
from collections import defaultdict
from queue import Queue

parser=argparse.ArgumentParser()
NUM_CARDS=13
parser.add_argument('--value_policy', type=str)
parser.add_argument('--testcase', type=str, default="")
parser.add_argument('--automate', default="")

class State:
    def __init__(self, point_to_change, full_val, numeric_val, sum):
        self.point_to_change=point_to_change
        self.full_val=full_val
        self.numeric_val=numeric_val
        self.sum=sum

def gray_code_on_the_fly(threshold, M=3, dict=None):
    if dict is None:
        dict={1:1, 2:2}
    K=NUM_CARDS
    state = State(0, [0]*K, 0, 0)
    place_values = [M ** (K - 1 - i) for i in range(K)]
    
    yield state
    
    q = [state]
    while q:
        state = q.pop()
        for i in range(state.point_to_change, NUM_CARDS):
            if state.full_val[i]==0:
                for j in range(1,M):
                    new_sum = state.sum + dict[j]*(i+1)
                    if new_sum>=threshold:
                        continue
                    to_return = State(i+1, state.full_val[:i]+[j]+state.full_val[i+1:], state.numeric_val+dict[j]*place_values[i], new_sum)
                    # assert to_return.numeric_val==sum(place_values[j]*to_return.full_val[j] for j in range(NUM_CARDS))
                    q.append(to_return)
                    yield to_return
        # for i in range(K):
        #     new_val = state[i] + direction[i]
        #     if 0 <= new_val < M:
        #         old_val = state[i]
        #         state[i] = new_val
                
        #         number += (new_val - old_val) * place_values[i]
                
        #         yield (state[:], number, old_val, new_val, i)
        #         break
        #     else:
        #         direction[i] *= -1
        # else:
        #     return

args=parser.parse_args()
class Decoder():
    def __init__(self, testcase, value_policy, automate):
        self.threshold=0
        self.bonus_val=0
        self.bonus_seq=()
        self.hands = []
        self.dictionary_of_states_to_numbers=defaultdict(int)
        self.automate=automate
        if not automate:
            self.parse_game_config(testcase)
        else:
            self.parse_game_config(automate, generate_all=True)
        self.learn_dict()
        self.parse_value_policy(value_policy)
        if not self.automate:
            for hand in self.hands:
                action=self.map_hand_to_action(hand)
                if automate:
                    print(" ".join(hand), " -> ", action)
                else:
                    print(action)
        else:
            cards = [f"{val}{suit}" for val in range(1, NUM_CARDS+1) for suit in ['H', 'D']]
            for state in gray_code_on_the_fly(self.threshold, M=4, dict={1:1, 2:1, 3:2}):
                hand = []
                for j in range(NUM_CARDS):
                    if state.full_val[j]==1:
                        hand.append(f"{j+1}H")
                    elif state.full_val[j]==2:
                        hand.append(f"{j+1}D")
                    elif state.full_val[j]==3:
                        hand.append(f"{j+1}H")
                        hand.append(f"{j+1}D")
                action=self.map_hand_to_action(hand)
                print(" ".join(hand), " -> ", action)

    def parse_game_config(self, testcase, generate_all=False):
        with open(testcase, 'r') as f:
            lines = f.readlines()
        self.threshold=int(lines[1].strip())
        self.bonus_val=int(lines[2].strip())
        self.bonus_seq=tuple(int(x) for x in lines[3].strip().split())
        self.hands=[line.split() for line in lines[5:]]
        # if generate_all:
        #     self.hands=[]
        #     self.cards = [f"{val}{suit}" for val in range(1, NUM_CARDS+1) for suit in ['H', 'D']]
        #     for i in range(1, 2**(2*NUM_CARDS)):
        #         hand = []
        #         val=0
        #         for j in range(2*NUM_CARDS):
        #             if (i >> j) & 1:
        #                 hand.append(self.cards[j])
        #                 val+= (j//2)+1
        #         if val < self.threshold:
        #             self.hands.append(hand)

    def learn_dict(self):
        self.num_actions=15
        self.dictionary_of_states_to_numbers[0]=-1
        counter=1
        for state in gray_code_on_the_fly(self.threshold):
            if state.sum>=self.threshold:
                continue
            self.dictionary_of_states_to_numbers[counter]=state.numeric_val
            counter+=1     

    def parse_value_policy(self, value_policy):
        with open(value_policy, 'r') as f:
            lines = f.readlines()
        lines=[line for line in lines if line.strip()]
        self.n=len(lines)
        self.values={}
        self.policy={}
        for i in range(self.n):
            l=lines[i].split()
            self.values[self.dictionary_of_states_to_numbers[i]]=float(l[0].strip())
            self.policy[self.dictionary_of_states_to_numbers[i]]=int(l[1].strip())

    def map_hand_to_action(self, hand):
        powers_of_3=[3**i for i in range(NUM_CARDS)][::-1]
        val=0
        card_map={}
        # print(hand)
        for card in hand[::-1]:
            numeric_value=int(card[:-1])
            card_map[numeric_value]=card[-1]
            val+=powers_of_3[numeric_value-1]
        optimal_action=self.policy[val]
        if optimal_action==0:
            return 0
        elif optimal_action==1:
            return 2*NUM_CARDS+1
        else:
            if card_map[optimal_action-1]=='H':
                return optimal_action-1
            else:
                return optimal_action+NUM_CARDS-1
Decoder(args.testcase, args.value_policy, args.automate)