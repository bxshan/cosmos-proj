import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
d=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/analysis/rescore-all-stages/a_rescore_all_stages.json")))
for role in ("single_channel_image_alone","single_channel_audio_alone","joint"):
    r=d["per_role"][role]
    print("==",role,"n_rows",r["n_rows"],"n_distinct",r["n_distinct"])
    for lvl in ("L0","L0_5","L1c","caps_token_len3plus_base_rate"):
        b=r[lvl]; print(f"   {lvl:32s} k={b['k']}/{b['n_rows']} distinct {b.get('k_distinct')}/{b.get('n_distinct')}")
print()
p=json.load(open(os.path.join(_cosmos_root(), "subsymbolic/controls/sampled-controls/p31_sampled_controls.json")))
print("== generation_config_requested ==",json.dumps(p["generation_config_requested"],indent=1))
print("== generation_config_model_default ==",json.dumps(p["generation_config_model_default"],indent=1)[:1500])
print("== control_artifacts ==",json.dumps(p["control_artifacts"],indent=1)[:6000])
