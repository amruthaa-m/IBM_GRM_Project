# IBM_GRM_Project

# Utilization Report Analyzer for Missing Compliance Checkpoints

A compliance monitoring application designed to analyze Utilization Reports and detect potential missing compliance checkpoints based on learner activity patterns.

It groups learner activities by Learner Email Address and Completion Date, calculates daily activity counts, and flags unique learner emails when their daily activity exceeds 50 valid learning activities in a single day. Learning activities with duration 0 are skipped from the analysis. The application generates a structured Excel summary report containing suspicious email details and suspicious rate percentage.

This project supports two execution modes:

1. Google Colab Notebook 
2. Streamlit Web Application (UI)

This application evaluates learner utilization reports to:

- Detect unusually high daily learning activity counts
- Identify potential missing compliance validation checkpoints
- Generate structured reports
- Calculate suspicious rate percentage

### Input Dataset Structure

The original dataset used for this analyzer contains the following fields:

- Learning activity - Title  
- Learning activity - ID  
- Learning activity - Duration  
- Delivery Type  
- Learning Source Name  
- Learner - Name  
- Learner - ID  
- Transcript status  
- Week of Day  
- Completion Date  
- Completion Time  
- Completed date  
- Time  
- User Registration Date  
- Learner Email Address  
- Learner Enrollment Date  
- Percent Of Expected Duration Complete  
- Expected Learning Duration  

While the dataset contains extensive metadata, only a focused subset of fields is used in compliance processing.

### Fields Used in Processing Logic

The compliance logic uses:

- Learner Email Address
- Learning activity - Duration
- Completion Date
- Transcript status

### Processing Logic

The analyzer performs the following steps:

1. Reads the uploaded `.xlsx` utilization report.
2. Filters records where `Transcript status` is `completed`, if the column exists.
3. Skips learning activities where `Learning activity - Duration` is 0 or less.
4. Handles `Completion Date` values that may contain `T` by splitting the value into date and time parts.
5. Groups activity records by `Learner Email Address` and completion date.
6. Identifies unique learner emails that completed more than 50 valid activities in a single day. Each suspicious email appears only once in the final output, even if it crossed the threshold on multiple days.
7. Calculates suspicious rate percentage using:

```text
(number of unique suspicious emails identified / total unique emails) * 100
```

### Output

The output is a single Excel file containing:

- Summary sheet
- Suspicious Emails sheet

The summary includes:

- Total unique emails analyzed
- Unique suspicious emails
- Suspicious rate %
- Activity threshold per email per day
- Duration 0 activities skipped

# How to Run the Project

---

## OPTION 1: Run Using Google Colab

1. Prepare your Google Drive.
2. Go to your Google Drive.
3. Create a new folder.
4. Upload the Excel file that needs to be analyzed and the `.ipynb` Colab notebook given in this repository inside the Drive folder.

Important:  
The dataset must be in `.xlsx` format and must contain the required column names listed above, as the compliance logic depends on these field names. If column names differ, the code may not run correctly.

5. When you run the Drive mounting cell:
   - A Google authentication window will appear.
   - Select your Google account.
   - Click **Allow Access**.
6. Update the input file path and output folder path in the notebook.
7. Run all cells.
8. The output Excel file will be saved in the configured Drive output folder.

## OPTION 2: Deploy on Streamlit (Quick)

The app can be hosted online easily using **Streamlit Community Cloud**.

Download the `streamlit_app.py` and `requirements.txt` files from this repository and add them to your newly created GitHub repository.

1. Go to [https://streamlit.io/cloud](https://streamlit.io/cloud) and sign in with GitHub.
2. Click **New App** and select GitHub.
3. Choose the newly created repository and the branch, usually `main`.
4. Set the main file path as:

```text
streamlit_app.py
```

5. Ensure the requirements file is set as:

```text
requirements.txt
```

6. Click **Deploy**.

Streamlit will automatically install all dependencies from `requirements.txt` and launch the app. Once deployed, you will get a public URL to access the app in your browser.

The Excel file can be uploaded in the Streamlit frontend. After running the analysis, the app displays the summary metrics and provides a downloadable Excel report.
