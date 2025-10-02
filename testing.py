# import ast
# from collections import defaultdict

# with open("testing.txt", "r") as f:
#     data = f.readlines()
#     data_str1 = data[0]
#     data_str2 = data[1]
# # Find the braces
# start = data_str1.find("{")
# end = data_str1.rfind("}") +1
# dict_str = data_str1[start:end]

# tmp_dict = ast.literal_eval(dict_str)

# C = defaultdict(int, tmp_dict)

# start = data_str2.find("{")
# end = data_str2.rfind("}") +1
# dict_str = data_str2[start:end]
# tmp_dict = ast.literal_eval(dict_str)
# P = defaultdict(int, tmp_dict)

# for key, val in C.items():
#     if key!=-1:
#         assert P[val][1]==key

import subprocess
i=5

subprocess.run(["python3", "encoder.py", "--game_config", f"./data/gameconfig/gameconfig_{i}.txt"], stdout=open("testing_encoder.txt", "w"))
subprocess.run(
    ["python3", "-u", "planner.py", "--mdp", "testing_encoder.txt"],
    stdout=open("planner_output.txt", "w")
)
subprocess.run(["python3", "decoder.py", "--value_policy", "planner_output.txt", "--automate", f"./data/gameconfig/gameconfig_{i}.txt"], stdout=open("decoder_output.txt", "w"))
# subprocess.run(["python3", "interpret.py", "--encoder_output", "testing_encoder.txt", "--planner_output", "planner_output.txt", "--testcase", f"./data/gameconfig/gameconfig_{i}.txt"], stdout=open("interpret_output.txt", "w"))
