exec(open("vv_family.py").read().split("B=200000")[0])
B=200000
res={}
for famname in ("b_corpus_empirical","b_uniform_in_class","a_uniform_alnum"):
    for sd in (11,22,33):
        gen=mk(sd)[famname]
        fakes=[gen() for _ in range(B)]
        for corpname,buck in (("A_ck5000_publishedSetA",A_ck5000),("P32_all_ckpts",P32_all)):
            r,Ts=percell(buck,fakes)
            res.setdefault((corpname,famname),[]).append(r)
for k,v in res.items():
    print(f"{k[0]:24s} {k[1]:20s} per_cell_L1 = {min(v):.5f} .. {max(v):.5f}   mean {sum(v)/len(v):.5f}")
