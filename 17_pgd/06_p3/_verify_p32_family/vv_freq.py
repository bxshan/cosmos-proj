exec(open("vv_family.py").read().split("L_pop=")[0])
print("top10", rl.most_common(10))
print("total letters", sum(rl.values()))
