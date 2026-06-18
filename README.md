# Championship Track Predictor

This project predicts Olympic participation and medal outcomes for individual running events using athletes' pre-Olympic season performances from World Athletics data.

The core question is:

> Given an athlete's performances before the Olympic Games, can we predict whether they make the Olympics or win a medal?

This project uses real, messy track and field data and focuses on practical data science problems such as data cleaning, athlete matching, event standardization, leakage prevention, feature engineering, class imbalance, and model evaluation.

## Current Scope

Current project scope:

* Olympic years: 1984–2016
* Sport: Athletics
* Events: individual running events

  * 100m
  * 200m
  * 400m
  * 800m
  * 1500m
  * 5000m
  * 10000m
  * Marathon
  * 100m hurdles
  * 110m hurdles
  * 400m hurdles
  * 3000m steeplechase
* Excludes:

  * Relays
  * Race walks
  * Field events
  * Combined events
  * Pre-1984 Olympic years

## Targets

The current targets are:

* `made_olympics`: whether an athlete appeared in the Olympic event that year
* `medaled`: whether an athlete won gold, silver, or bronze

The first baseline model focuses on predicting `made_olympics`.

Future versions may add:

* `made_final`
* `round_reached`
* `olympic_place`

Those require fuller round-by-round Olympic results.

## Data Sources

Raw data is not included in this repository.

Datasets used:

1. World Athletics Database
   Used for athlete performances before each Olympics.

2. World Athletics All-Time Rankings
   Used for additional performance/ranking context and coverage checks.

3. Olympic Track & Field Results
   Used during initial exploration.

4. 120 Years of Olympic History: Athletes and Results
   Used to create Olympic participation and medal labels.

## Data Setup

Install the Kaggle API:

```bash
pip install kaggle
```

Create a Kaggle API token from your Kaggle account settings.

Do not commit your `kaggle.json` file. It contains private credentials and is ignored by `.gitignore`.

To download the datasets, run:

```bash
python scripts/download_data.py
```

Expected raw data folder structure after downloading:

```text
data/
  olympics/
  olympic_history/
  world-athletics-database/
  world-athletics_all-time-top-lists/
```

## Project Structure

```text
championship-track-predictor/
│
├── assets/
│   ├── participation_feature_importance.png
│   └── medal_feature_importance.png
│
├── data/
│   └── README.md
│
├── notebooks/
│   ├── 01_data_cleaning_and_matching.ipynb
│   ├── 02_feature_engineering.ipynb
│   ├── 03_baseline_modeling.ipynb
│   └── 04_medal_modeling.ipynb
│
├── scripts/
│   └── download_data.py
│
├── README.md
└── .gitignore
```

The `data/` folder is ignored by Git because the raw and generated datasets are too large to include in the repository. The `data/README.md` file documents the expected data folder structure.

## Notebook Overview

### 01 Data Cleaning and Matching

This notebook:

* Loads raw Olympic and World Athletics datasets
* Standardizes event names
* Converts mile performances into 1500m-equivalent performances
* Parses running marks into seconds
* Filters to modern Olympic years, 1984–2016
* Creates Olympic labels from the 120 Years Olympic History dataset
* Builds an Olympic-year candidate pool from World Athletics performances
* Uses exact and token-containment name matching to identify Olympic participants
* Saves cleaned intermediate datasets

Important leakage prevention step:

* Only performances before the Olympic opening date are used.

### 02 Feature Engineering

This notebook creates model-ready features, including:

* `season_best`
* `season_avg`
* `season_median`
* `season_std`
* `race_count`
* `most_recent_mark`
* `days_since_last_race`
* `best_results_score`
* `avg_results_score`
* `best_rank`
* event/year ranking features
* country/event ranking features
* top-1, top-2, and top-3 country indicators
* prior Olympic experience features

Leakage-prone columns, such as same-year Olympic counts, are excluded from the modeling dataset.

### 03 Baseline Modeling

This notebook trains a baseline model for predicting `made_olympics`.

Current baseline:

* Model: Logistic Regression
* Train years: 1984–2012
* Test year: 2016
* Target: `made_olympics`

Current 2016 baseline performance:

```text
Accuracy: 0.82
Precision: 0.58
Recall: 0.85
F1: 0.69
ROC-AUC: 0.90
Average Precision: 0.70
```

Top-k event/sex evaluation on 2016:

```text
Top 3 per event/sex: 58 of 66 selected athletes made the Olympics
Top 5 per event/sex: 90 of 110 selected athletes made the Olympics
Top 8 per event/sex: 139 of 176 selected athletes made the Olympics
Top 20 per event/sex: 313 of 440 selected athletes made the Olympics
```

## Current Modeling Approach

The model is trained chronologically.

Instead of randomly splitting rows, the project trains on past Olympic cycles and tests on a later Olympic year. This better reflects the real prediction task:

> Train on historical Olympic cycles, then predict a future Olympic cycle.

Current split:

```text
Train: 1984–2012
Test: 2016
```

## Results

Two separate prediction tasks were evaluated using expanding-window validation across Olympic cycles from 2000–2016.

For each holdout year, models were trained only on earlier Olympic cycles. This prevents future Olympic outcomes from leaking into training data.

### Olympic Participation Prediction

The participation model predicts whether an athlete who recorded a pre-Olympic season performance ultimately appeared in that Olympic event.

Gradient Boosting was the strongest overall model.

| Model               | Mean ROC-AUC | Mean Average Precision | Mean Precision | Mean Recall |    Mean F1 |
| ------------------- | -----------: | ---------------------: | -------------: | ----------: | ---------: |
| Logistic Regression |       0.8707 |                 0.6687 |         0.5220 |  **0.8780** |     0.6524 |
| Random Forest       |       0.8682 |                 0.6752 |     **0.6304** |      0.5903 |     0.6070 |
| Gradient Boosting   |   **0.8789** |             **0.6946** |         0.5391 |      0.8523 | **0.6585** |

On the 2016 holdout cycle, Gradient Boosting also produced the strongest event-level rankings:

| Top-k athletes per event/sex | Actual Olympians identified |
| ---------------------------- | --------------------------: |
| Top 3                        |                     60 / 66 |
| Top 5                        |                    94 / 110 |
| Top 8                        |                   142 / 176 |
| Top 10                       |                   177 / 220 |
| Top 20                       |                   316 / 440 |

The strongest predictor of Olympic participation was an athlete's pre-Olympic rank within their own country and event.

![Olympic participation feature importance](assets/participation_feature_importance.png)

Ablation testing showed that removing country-selection features substantially reduced performance:

| Model                              | ROC-AUC | Average Precision |     F1 |
| ---------------------------------- | ------: | ----------------: | -----: |
| Full Gradient Boosting model       |  0.9062 |            0.7193 | 0.6894 |
| Without country-selection features |  0.7992 |            0.5697 | 0.5386 |

This suggests that Olympic participation is shaped not only by global ability, but also by whether an athlete is among the strongest competitors from their own country in that event.

### Olympic Medal Prediction

The medal model predicts whether an athlete who made the Olympics won a medal.

The medal dataset contains 4,110 Olympic-participant rows, including 450 medalists. The overall medal rate is 10.95%.

| Model               | Mean ROC-AUC | Mean Average Precision | Mean Precision | Mean Recall |    Mean F1 |
| ------------------- | -----------: | ---------------------: | -------------: | ----------: | ---------: |
| Logistic Regression |       0.8791 |                 0.4497 |         0.3483 |      0.7002 |     0.4638 |
| Gradient Boosting   |   **0.8874** |             **0.4879** |     **0.3582** |  **0.7617** | **0.4857** |

Both models performed similarly when limited to the top three medal contenders in each event and sex group:

| Model               | Mean Top-3 Precision | Mean Top-3 Medalist Recall |
| ------------------- | -------------------: | -------------------------: |
| Logistic Regression |               0.4561 |                 **0.5372** |
| Gradient Boosting   |           **0.4563** |                     0.5357 |

For medal prediction, the strongest signal shifted from country-relative standing to global event standing.

![Olympic medal prediction feature importance](assets/medal_feature_importance.png)

The most important medal-prediction features included:

* Pre-Olympic global event rank by season-best performance
* Global competition-quality rank
* Average competition result score
* Days since the athlete's most recent recorded race
* Best competition ranking during the season

### Key Findings

* Olympic participation is strongly influenced by within-country selection context.
* Medal prediction is more strongly driven by global event standing and competition quality.
* Gradient Boosting performed best overall for both participation and medal prediction.
* Tactical championship events can remain difficult to predict from season performance alone.

For example, the 2016 men's 1500m final was an unusually slow tactical race followed by a very fast final lap. The model ranked several athletes with stronger season-best performances above eventual medalists Matthew Centrowitz and Nick Willis, illustrating a limitation of using pre-championship performance data without tactical or race-shape features.


## Key Data Cleaning Choices

### Event Standardization

World Athletics and Olympic datasets use different event names.

Examples:

```text
100 Metres -> 100m
1500 Metres -> 1500m
3000 Metres Steeplechase -> 3000m Steeplechase
```

### Mile Conversion

World Athletics includes mile results, but the Olympic label dataset does not.

Mile performances are converted into approximate 1500m-equivalent performances using:

```text
1500m equivalent = mile time in seconds × (1500 / 1609.344)
```

These converted performances are used only as extra context for 1500m athletes.

### Name Matching

Athlete matching is difficult because datasets use different name formats.

Examples:

```text
WA:       Asbel KIPROP
Olympic:  Asbel Kipruto Kiprop

WA:       Bernard LAGAT
Olympic:  Bernard Kipchirchir Lagat

WA:       Noah NGENY
Olympic:  Noah Kiprono Ngeny
```

The project uses:

* normalized names
* country
* sex
* event
* Olympic year
* token-containment matching for middle-name differences

### Leakage Prevention

The project only uses athlete performances before the Olympic opening date for that year.

Examples:

```text
1984 cutoff: 1984-07-28
1988 cutoff: 1988-09-17
1992 cutoff: 1992-07-25
1996 cutoff: 1996-07-19
2000 cutoff: 2000-09-15
2004 cutoff: 2004-08-13
2008 cutoff: 2008-08-08
2012 cutoff: 2012-07-27
2016 cutoff: 2016-08-05
```

## Known Limitations

* World Athletics data does not contain every athlete performance.
* Matching athletes across datasets is imperfect.
* `made_final` is not currently modeled because the Olympic history dataset does not contain round-by-round results.
* Height and weight are not used in the first model because they are mostly available only for Olympic athletes, which could leak target information.
* Ethnicity is not used because it is sensitive, generally unavailable, and not appropriate to infer.
* Olympic team selection rules vary by country and year.
* Some athletes may appear in the World Athletics data for an event they did not contest at the Olympics.

## Future Work

Planned next steps:

* Train Random Forest and Gradient Boosting models
* Compare models using chronological validation
* Tune classification thresholds
* Add medal prediction as a second target
* Add World Championship outcomes to increase sample size
* Add fuller Olympic results if round/final data is available
* Improve athlete matching with more robust fuzzy matching
* Add country-level historical strength features
* Add event-depth features from yearly World Athletics rankings
* Add charts and model comparisons to the README

## Project Status

Current status:

* Data cleaning pipeline complete
* Feature engineering pipeline complete
* First logistic regression baseline complete
* Initial 2016 test results are promising

This is an active work in progress.
