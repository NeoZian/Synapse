"""Train the demonstration forecasting model and export its synthetic dataset."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root))
from synthetic import generate_ml_training, write_cohort_csv
from engines import training_pipeline

if __name__=="__main__":
    X,y=generate_ml_training()
    path=root/"data"/"synthetic_ml_training.csv"
    X.assign(next_quiz_pct=y).round(2).to_csv(path,index=False)
    print("Synthetic ML dataset:",path)
    print("Synthetic evaluation dataset:",write_cohort_csv())
    print("Hold-out results:",training_pipeline())
