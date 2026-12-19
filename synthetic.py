"""Reproducible fictional data; NEVER present it as real student evidence."""
from pathlib import Path
import numpy as np
import pandas as pd

SEED=20271121
FEATURES=["mastery_pct","recent_quiz_pct","baseline_pct","attempts",
          "completed_ratio","events","minutes","days_inactive"]


def synthetic_cohort(n=240,seed=SEED):
    if n < 8 or n % 2:
        raise ValueError("Synthetic study size must be even and at least 8.")
    rng=np.random.default_rng(seed)
    arm=np.array(["adaptive"]*(n//2)+["control"]*(n//2))
    rng.shuffle(arm)
    pre=np.clip(rng.normal(52,13,n),12,88)
    active=(arm=="adaptive")
    # A SIMULATED intervention effect (+7 pts), intentionally introduced.
    # Thus p-values from these rows cannot be used to claim efficacy.
    gain=np.clip(11+7*active+0.10*(55-pre)+rng.normal(0,9,n),-15,40)
    post=np.clip(pre+gain,0,100)
    events=np.maximum(1,rng.poisson(16+6*active,n))
    minutes=np.clip(events*4.2+rng.normal(0,20,n),5,260)
    satisfaction=np.clip(np.rint(rng.normal(3.4+0.4*active,0.8,n)),1,5)
    retention=np.clip(post+rng.normal(-5,6,n),0,100)
    out=pd.DataFrame({"learner_id":[f"SYN-{i:04d}" for i in range(1,n+1)],
                      "arm":arm,"pre":np.round(pre,1),"post":np.round(post,1),
                      "events":events.astype(int),"minutes":np.round(minutes,1),
                      "satisfaction":satisfaction.astype(int),
                      "retention":np.round(retention,1),"origin":"SYNTHETIC"})
    return out


def generate_ml_training(n=3600,seed=SEED+17):
    rng=np.random.default_rng(seed)
    mastery=rng.uniform(5,95,n)
    recent=np.clip(mastery+rng.normal(0,18,n),0,100)
    baseline=np.clip(mastery*0.7+rng.normal(14,18,n),0,100)
    attempts=rng.poisson(4,n)
    completed=rng.uniform(0,1,n)
    events=np.clip(rng.poisson(7+attempts*3,n),0,150)
    minutes=np.maximum(0,events*4+rng.normal(0,20,n))
    inactive=rng.exponential(6,n)
    # Simulated latent outcome, predictable but noisy; no human outcomes.
    next_score=np.clip(10+0.31*mastery+0.27*recent+0.14*baseline+
                       10*completed+0.28*np.minimum(attempts,12)+
                       0.04*np.minimum(minutes,200)-0.27*inactive+
                       rng.normal(0,9,n),0,100)
    features=pd.DataFrame({"mastery_pct":mastery,"recent_quiz_pct":recent,
                           "baseline_pct":baseline,"attempts":attempts,
                           "completed_ratio":completed,"events":events,
                           "minutes":minutes,"days_inactive":inactive})
    return features,pd.Series(next_score,name="next_quiz_pct")


def write_cohort_csv(path=None):
    path=Path(path or Path(__file__).resolve().parent/"data"/"synthetic_cohort.csv")
    path.parent.mkdir(parents=True,exist_ok=True)
    synthetic_cohort().to_csv(path,index=False)
    return path


if __name__=="__main__":
    print(write_cohort_csv())
