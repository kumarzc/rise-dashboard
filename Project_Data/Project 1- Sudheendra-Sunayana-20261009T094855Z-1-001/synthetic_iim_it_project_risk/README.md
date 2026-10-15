# FinFlow Synthetic Agile Project Dataset

Purpose
-------
Synthetic, internally consistent project artifacts for an IIM academic project on AI-based IT project risk prediction.

Project
-------
- Project ID: FINFLOW-001
- Product: FinFlow, B2B financial workflow automation SaaS
- Methodology: Agile Scrum
- Sprint length: 2 weeks
- Sprints: 24
- Team members: 14
- All data is synthetic and contains no real-person or confidential information.

Recommended ML target
---------------------
`project_risk_labels.xlsx` provides sprint-level labels:
- Low: risk score < 30
- Medium: 30-54.99
- High: 55-74.99
- Critical: >= 75

Primary modeling dataset
------------------------
`project_risk_features.xlsx` is a sprint-level feature table suitable as a starting point for supervised learning.

Important modeling note
-----------------------
Do NOT use `risk_score` or `risk_label` as model features. They are targets.
For realistic evaluation, use time-aware splitting: earlier sprints for training and later sprints for validation/test.

Suggested research workflow
---------------------------
1. EDA and correlation analysis
2. Feature engineering
3. Time-aware train/test split
4. Logistic Regression / Decision Tree / Random Forest / Gradient Boosting
5. Class imbalance analysis
6. Precision, recall, F1 and ROC-AUC
7. SHAP or permutation importance for explainability
8. Sprint-level early-warning dashboard
9. Error analysis and limitations

Entity keys
-----------
project_id -> project
sprint_id -> sprint
user_story_id -> user story
task_id -> task
defect_id -> defect
risk_id -> risk
employee_id -> team member
release_id -> release
