import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
import numpy as np
import pandas as pd

df = sns.load_dataset('titanic')
print(df.dtypes)

# Output

# survived          int64
# pclass            int64
# sex                 str
# age             float64
# sibsp             int64
# parch             int64
# fare            float64
# embarked            str
# class          category
# who                 str
# adult_male         bool
# deck           category
# embark_town         str
# alive               str
# alone              bool
# dtype: object


X = df.drop(columns=['survived', 'alive'])
y = df['survived']

print("Features shape:", X.shape)
print("Target shape:", y.shape)


# Output
# Features shape: (891, 13)
# Target shape: (891,)

print(pd.crosstab(df['class'], df['pclass']))
print(pd.crosstab(df['embarked'], df['embark_town']))

#OUTPUT AND COMMENT
#pclass    1    2    3
#class                
#First   216    0    0
#Second    0  184    0
#Third     0    0  491
#embark_town  Cherbourg  Queenstown  Southampton
#embarked                                       
#C                  168           0            0
#Q                    0          77            0
#S                    0           0          644

# Found out class/pclass and embarked/embark_town are copies of each other (crosstab proves it).
# I left them in because today was about ColumnTransformer, not picking features.
# Next time I'd drop one from each pair. Claude pointed this out when reviewing my code.

numeric_cols = X.select_dtypes(include='number').columns.tolist()

categorical_cols = X.select_dtypes(
    include=['object', 'category', 'bool', 'str']
).columns.tolist()

# pclass is a category, not a continuous measurement
numeric_cols.remove('pclass')
categorical_cols.append('pclass')

print("Numerical:", numeric_cols)
print("Categorical:", categorical_cols)

#OUTPUT
#Numerical: ['age', 'sibsp', 'parch', 'fare']
#Categorical: ['sex', 'embarked', 'class', 'who', 'adult_male', 'deck', 'embark_town', 'alone', 'pclass']


num_pipeline = Pipeline([
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', StandardScaler())
])

cat_pipeline = Pipeline([
    ('imputer', SimpleImputer(strategy='constant', fill_value='missing')),
    ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
])

print(num_pipeline)
print(cat_pipeline)
#OUTPUT
#Pipeline(steps=[('imputer', SimpleImputer(strategy='median')),
#                ('scaler', StandardScaler())])
#Pipeline(steps=[('imputer',
#                 SimpleImputer(fill_value='missing', strategy='constant')),
#                ('encoder',
#                 OneHotEncoder(handle_unknown='ignore', sparse_output=False))])

#These show the recipe, not data
preprocessor = ColumnTransformer([
    ('num', num_pipeline, numeric_cols),
    ('cat', cat_pipeline, categorical_cols)
])


X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

full_pipeline = Pipeline([
    ('preprocessor', preprocessor),
    ('model', LogisticRegression(max_iter=1000))
])

full_pipeline.fit(X_train, y_train)

y_pred = full_pipeline.predict(X_test)

print(y_pred[:10])
#OUTPUT
#[0 0 0 0 1 1 1 0 0 0]

print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

#OUTPUT
#Accuracy: 0.8268156424581006
#              precision    recall  f1-score   support
#
#           0       0.84      0.88      0.86       110
#           1       0.80      0.74      0.77        69
#
#    accuracy                           0.83       179
#   macro avg       0.82      0.81      0.81       179
#weighted avg       0.83      0.83      0.83       179

print("Predicted survivors:", np.sum(y_pred == 1))
print("Predicted non-survivors:", np.sum(y_pred == 0))

print("Actual survivors:", np.sum(y_test == 1))
print("Actual non-survivors:", np.sum(y_test == 0))
#OUTPUT
#Predicted survivors: 64
#Predicted non-survivors: 115
#Actual survivors: 69
#Actual non-survivors: 110

print(X_train['embarked'].unique())


fake_passenger = X_test.iloc[[0]].copy()

fake_passenger['embarked'] = 'Z'

prediction = full_pipeline.predict(fake_passenger)

print("Prediction:", prediction)


# Output and comment
# 1. Output:
#    StringArray>
# ['S', 'C', 'Q', nan]
# Length: 4, dtype: str
# 2. Prediction: [0] (prediction for fake passenger)
# 3. No, I didn't encounter an error


# 1. Without the handle_unknown='ignore', the OneHotEncoder won't process the unknown categories and will crash the api
# 2. The user gets nothing and trust drops; ignore means the user still gets an answer
# 3. The downside is Less trustworthy prediction, and ways to catch it includes logging every unseen category and retraining the model on fresh data


fitted_preprocessor = full_pipeline.named_steps['preprocessor']

X_train_processed = fitted_preprocessor.transform(X_train)

print("Original shape:", X_train.shape)
print("Processed shape:", X_train_processed.shape)


feature_names = fitted_preprocessor.get_feature_names_out()

print("Total processed features:", len(feature_names))
print("First 10 feature names:")

print(feature_names[:10])


# Output and comment
# Original shape: (712, 13)
# Processed shape: (712, 35)
 
# Total processed features: 35
# First 10 feature names:
# ['num__age' 'num__sibsp' 'num__parch' 'num__fare' 'cat__sex_female'
#  'cat__sex_male' 'cat__embarked_C' 'cat__embarked_Q' 'cat__embarked_S'
#  'cat__embarked_missing']

# COMMENTS
# 9 categorical columns became 31, so one-hot added 22 columns
# If occupation had 14 categories,it will give 14 columns because sklearn makes one column per category and doesn't drop any by default


# Branch 1 (numbers): income, age and account age go through a SimpleImputer, then a StandardScaler
# Branch 2 (categories): state, employment type and education go through a SimpleImputer, then a OneHotEncoder(with handle_unknown='ignore' because without it the OneHotEncoder won't process the unknown categories and will crash the api)
# Branch 3 (text): loan_purpose goes through text TfidfVectorizer            
# All three go into ColumnTransformer and then the model(LogisticRegression).

# Why is TfidfVectorizer more appropriate for:
# "I need money to expand my provisions shop"
# than OneHotEncoder?
# because we are not trying to give it some binary encoding , the meaning of that text in particular is of importance here
# OneHotEncoder is designed for distinct categorical values, whereas TF-IDF is designed to represent text using its vocabulary and word frequencies.
# OneHotEncoder would treat each whole sentence as one category, so a new loan purpose would be an unseen category and come out as all zeros. TF-IDF breaks the sentence into words, so a new sentence can still share words the model has learned from.