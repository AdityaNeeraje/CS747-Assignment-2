import sys
import argparse
import pulp as pl
import numpy as np
from collections import defaultdict
from queue import Queue

parser=argparse.ArgumentParser()
NUM_CARDS=13

parser.add_argument('--game_config', type=str)
args=parser.parse_args()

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
        # print(state.full_val, state.numeric_val, state.sum)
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

class Encoder():
    def __init__(self, game_config):
        self.threshold=0
        self.bonus_val=0
        self.bonus_seq=()
        self.parse_game_config(game_config)
        self.encode()

    def parse_game_config(self, game_config):
        with open(game_config, 'r') as f:
            lines = f.readlines()
        lines=[line for line in lines if line.strip()]
        self.threshold=int(lines[1].strip())
        self.bonus_val=int(lines[2].strip())
        self.bonus_seq=tuple(int(x) for x in lines[3].strip().split())
    
    def compute_bonus(self, state):
        if all(state[i-1]>0 for i in self.bonus_seq):
            return self.bonus_val
        return 0

    def encode(self):
        self.n=2*self.threshold+1
        self.num_actions=2+NUM_CARDS
        powers_of_3=[3**i for i in range(NUM_CARDS)][::-1]
        transitions=[]
        val=0
        dictionary_of_numbers_to_states=defaultdict(int)
        dictionary_of_numbers_to_states[-1]=0
        counter=1
        for state in gray_code_on_the_fly(self.threshold):
            # val+=new_val*(changed_index+1)
            # val-=old_val*(changed_index+1)
            val=state.sum
            # assert val==sum((i+1)*new_state[i] for i in range(13))
            if val>=self.threshold:
                continue
            dictionary_of_numbers_to_states[state.numeric_val]=counter
            counter+=1
            num_transitions=2*NUM_CARDS-sum(state.full_val)
            transitions.append((state.numeric_val, 1, -1, 1.0, val+self.compute_bonus(state.full_val)))
            state_0_actions=defaultdict(int)
            for i in range(NUM_CARDS):
                if state.full_val[i]==2:
                    continue
                new_number=state.numeric_val+powers_of_3[i]
                new_val=val+(i+1)
                if new_val>=self.threshold:
                    new_number=-1
                state_0_actions[new_number]+=(2-state.full_val[i])
            for new_number, result in state_0_actions.items():
                transitions.append((state.numeric_val, 0, new_number, result/num_transitions, 0))
            for card_in_hand in range(NUM_CARDS):
                if state.full_val[card_in_hand]==0:
                    continue
                state_1_actions_for_this_card=defaultdict(int)
                for card_picked in range(NUM_CARDS):
                    if state.full_val[card_picked]==2:
                        continue
                    new_val=val+(card_picked+1)
                    new_val-=(card_in_hand+1)
                    new_number=state.numeric_val+powers_of_3[card_picked]-powers_of_3[card_in_hand]
                    if new_val>=self.threshold:
                        new_number=-1
                    state_1_actions_for_this_card[new_number]+=(2-state.full_val[card_picked])
                for new_number, result in state_1_actions_for_this_card.items():
                    transitions.append((state.numeric_val, card_in_hand+2, new_number, result/num_transitions, 0))
        # for old_state, action, new_state, prob, reward in transitions:
        #     if old_state not in dictionary_of_numbers_to_states:
        #         dictionary_of_numbers_to_states[old_state]=counter
        #         counter+=1
        #     if new_state not in dictionary_of_numbers_to_states:
        #         dictionary_of_numbers_to_states[new_state]=counter
        #         counter+=1
        # print(dictionary_of_numbers_to_states)
        with sys.stdout as f:
            f.write(f"numStates {len(dictionary_of_numbers_to_states)}\n")
            f.write(f"numActions {self.num_actions}\n")
            f.write(f"end 0\n")
            for start, action, end, prob, reward in transitions:
                f.write(f"transition {dictionary_of_numbers_to_states[start]} {action} {dictionary_of_numbers_to_states[end]} {reward} {prob}\n")
            f.write("mdptype episodic\n")
            f.write("discount 1.0\n")
        # numbers_to_val={}
        # for number in dictionary_of_numbers_to_states.keys():
        #     val=0
        #     state=[]
        #     for i in range(13):
        #         val+=((number//(3**(12-i)))%3)*(i+1)
        #         state.append((number//(3**(12-i)))%3)
        #     numbers_to_val[dictionary_of_numbers_to_states[number]]=(val, state)
        # print(numbers_to_val)
encoder=Encoder(args.game_config)