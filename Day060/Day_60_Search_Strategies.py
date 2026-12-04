import time
import numpy as np
from sklearn.datasets import  load_breast_cancer
from sklearn.model_selection import train_test_split, GridSearchCV, RandomizedSearchCV, StratifiedKFold

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

from scipy.stats import randint, loguniform



data = load_breast_cancer()
X,y = data.data,data.target
X_train, X_test, y_train, y_test =train_test_split(X,y, test_size = 0.2, random_state = 42,stratify=y )

cv = StratifiedKFold(n_splits=5,shuffle=True,random_state=42)

pipe = Pipeline([
    ('scaler' , StandardScaler()),
    ('model' , RandomForestClassifier(random_state = 42))
              ])

param_grid = {
    'model__n_estimators':[50, 100, 200, 400],
    'model__max_depth':[2, 4, 8, 16, None],
    'model__min_samples_split':[2, 5, 10, 20]
}

combinations = (
    len(param_grid['model__n_estimators'])*len(param_grid['model__max_depth'])*len(param_grid['model__min_samples_split'])
    )

total_fits = combinations*5

print("Combination:", combinations)
print("Total fits", total_fits)

grid_search = GridSearchCV(pipe,
                           param_grid,
                           cv=cv,
                           scoring= 'f1',
                           n_jobs=-1
                           )

start = time.time()
grid_search.fit(X_train,y_train)
grid_time = time.time()-start

print(f"Grid time: {grid_time:.2f}s")
print(f"Best Params: {grid_search.best_params_}")
print(f"Best score: {grid_search.best_score_:.4f}")

score_per_sec_GS = grid_search.best_score_/grid_time

print("Score per sec (GS): ", score_per_sec_GS)


# OUTPUT 
# Combination: 80
# Total fits 400
# Grid time: 678.64s
# Best Params: {'model__max_depth': 8, 'model__min_samples_split': 2, 'model__n_estimators': 100}
# Best score: 0.9717


param_dist = {
    'model__n_estimators':randint(50, 401),
    'model__max_depth':[2, 4, 8, 16, None],
    'model__min_samples_split':randint(2, 21)
}

Randomized_Search = RandomizedSearchCV(pipe,
                           param_distributions=param_dist,
                           n_iter=80,
                           cv=cv,
                           scoring= 'f1',
                           random_state=42,
                           n_jobs=-1
                           )


start = time.time()
Randomized_Search.fit(X_train,y_train)
Randomized_Search_time = time.time()-start

print(f"Randomized_Search_time: {Randomized_Search_time:.2f}s")
print(f"Best Params: {Randomized_Search.best_params_}")
print(f"Best score: {Randomized_Search.best_score_:.4f}")

score_per_sec_RS = Randomized_Search.best_score_/Randomized_Search_time

print("Score per sec (RS): ", score_per_sec_RS)

print("Difference: ", score_per_sec_GS-score_per_sec_RS)


# OUTPUT
# Randomized_Search_time: 542.90s
# Best Params: {'model__max_depth': 16, 'model__min_samples_split': 6, 'model__n_estimators': 86}
# Best score: 0.9687
# Score per sec (RS):  0.0017842322005206825
# Difference:  -0.00035243770556069097

#TASK 2
# MY COMMENT
# Three observations:
# 1. Grid won on raw score: 0.9717 versus 0.9687.
# 2. Random won on execution time: 542.90 seconds versus 678.64 seconds. That's approximately 136 seconds saved.
# 3. Random won on score per second: 0.001784 versus 0.001432.

lu = loguniform(1e-3, 1e2).rvs(size=15, random_state=42)
lin = np.linspace(0.001, 100, 15)

print(np.sort(lu))
print(lin)

print("loguniform in 0.01-1:", np.sum((lu >= 0.01) & (lu <= 1)))

print("linspace in 0.01-1:", np.sum((lin >= 0.01) & (lin <= 1)))


# TASK 3
# My comment
# The loguniform method gave more attention to the 0.01-1 region, as that method gives attention to smaller values, distributes samples across orders of magnitude, giving smaller value ranges more opportunity to be explored, useful for `C`, `alpha`, and learning rates because good values can differ by factors of 10, rather than by fixed numerical increments &#x20;

# This is not  a guarantee that loguniform always produces more samples in every small interval. It's random sampling.
 
# But over many attempts, the probability of exploring each decade remains equal.

print("GRID:", grid_search.best_score_, grid_time)
print("RANDOM:", Randomized_Search.best_score_, Randomized_Search_time)

# TASK 4
# Grid Search: when the combination (small number of hyperparameters combination) is relatively low
# RandomizedSearchCV:  when the number of hyperparameters is many
# HalvingRandomSearchCV:  when you have a large dataset and search space and want to find the optimal hyperparameters quickly

# Grid Search on 10000 hyperparameters will be very slow on large spaces and exhaust our computational budget, i would recommend successive halving search&#x20;

# Hyperparameters combination selection happens in the inner loop; the outer loop is responsible for model selection and score comparison, splits dataset into training and test folds, evaluates the best model based on each fold from the inner loop hyperparameters combination and average their scores for performance estimates, it shouldn't participate in hyperparameter selection to prevent data leakages and overfitting
