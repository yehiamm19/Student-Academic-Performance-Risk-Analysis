# Deployment checklist

## Public app

**Live:** https://student-academic-performance-risk-analysis-project-3.streamlit.app/

Verified from a signed-out browser session: the page loads, the models fit, and all four tabs render without an error. Screenshots of each tab are in `docs/screenshots/`.

## Google Colab copies

The eight notebooks were uploaded to Google Drive (Colab Notebooks folder) so they open as proper notebooks with their saved outputs:

- 01 Data Understanding: https://colab.research.google.com/drive/1_q93b8GytaiGObp4FRrj9oAb7J80Odyt
- 02 Exploratory Data Analysis: https://colab.research.google.com/drive/1E1IL3FlLYL9zdYEHe_75R3Dgvhy9awUj
- 03 Preprocessing and Feature Engineering: https://colab.research.google.com/drive/1aTkg2cYXCfe8D95vDcA9Oa2TQcr2sOri
- 04 Classification Models: https://colab.research.google.com/drive/1On9iwk-92m_BjV-WAXQlFb_6DdB0qiZ2
- 05 Regression Models: https://colab.research.google.com/drive/1v91O3_N23mVTIKvyAM__NW4f4RMa0-1R
- 06 Student Behavior Clustering: https://colab.research.google.com/drive/1Ex1niIAVYrBeQ8uUJY5T2SQIm-JZ3_3G
- 07 Assistant and Insights: https://colab.research.google.com/drive/1M7BS86h9xdJOMhKqB5GMCNGY40uHB5Ww
- Project Overview: https://colab.research.google.com/drive/1WRSgWlUDEQmTJFOopoCo3seoVuXMQGnw

Runtime note: open one notebook at a time. In the Files pane, upload `student-por.csv`, `student_preprocessing.py`, and `project_assistant.py` to `/content` (the same folder the notebook runs from) when the runtime is fresh, then Run all.

## 1. Publish the repository

```powershell
git init
git add .
git commit -m "Student Performance Lab: notebooks, report, and Streamlit app"
```

Create an empty repository on GitHub, then:

```powershell
git remote add origin https://github.com/<account>/<repo>.git
git branch -M main
git push -u origin main
```

`.gitignore` already excludes `__pycache__`, virtual environments, notebook checkpoints, and the local zip. Do not commit `.streamlit/secrets.toml`; the app needs no secrets.

## 2. Deploy the app

Streamlit Community Cloud:

1. Go to share.streamlit.io and choose **Create app**.
2. Pick the repository, the `main` branch, and `streamlit_app.py` as the entry point.
3. Select a Python version that can install `requirements.txt`. The pinned versions were tested on Python 3.14. If the platform does not offer it, loosen the pins in a copy of the file rather than guessing new ones.
4. Deploy, wait for the build, and open the public URL in a signed-out browser window.

Other hosts (Render, Railway, Hugging Face Spaces) run the same entry point with:

```bash
python -m streamlit run streamlit_app.py --server.port $PORT --server.address 0.0.0.0
```

## 3. Verify before submission

- [x] Public URL opens without signing in and the models load (the masthead shows 649 records).
- [x] Prediction returns a grade, a band, and three probabilities.
- [x] What-If shows a baseline, a scenario, and the change for one modified field.
- [x] Behavior groups filter and both charts render.
- [x] Ask the data answers the example questions and falls back honestly.
- [x] No error appears in the app or the browser console.
- [ ] The repository README names the public URL (added; confirm it after the next push).

## 4. Demonstration materials

- [ ] Presentation: problem, dataset, method, results, insights, limitations, future work, deployment.
- [ ] 3-5 minute screen recording: Prediction, What-If with three scenarios, Behavior groups, Ask the data with three questions.
- [ ] Every team member can explain each notebook and the app code.

## 5. Links

| Deliverable | Link |
| --- | --- |
| Public app | https://student-academic-performance-risk-analysis-project-3.streamlit.app/ |
| GitHub repository | _add the repository URL_ |
| Presentation | _pending_ |
| Demo recording | _pending_ |
