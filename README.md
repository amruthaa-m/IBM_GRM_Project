# IBM_GRM_Project

# Utilization Report Analyzer for Missing Compliance Checkpoints

A compliance monitoring application designed to analyze Utilization Reports and detect potential missing compliance checkpoints based on learner activity patterns.
It groups learner activities by Learner ID and Completion Date, calculates daily activity counts, and flags learners when their daily activity exceeds 50. It generates structured Excel reports of flagged users showing individual learner activity, total learning duration per day,

This project supports two execution modes:

1.  Google Colab Notebook 
2.  Streamlit Web Application (UI)

This application evaluates learner utilization reports to:

- Detect unusually high daily learning activity counts
- Identify potential missing compliance validation checkpoints
- Generate structured reports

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

- Learner - Name  
- Learner - ID  
- Learning activity - Title  
- Learning activity - ID  
- Learning activity - Duration  
- Completion Date  
- Transcript status

#  How to Run the Project

---

## OPTION 1: Run Using Google Colab

1. Prepare Your Google Drive
2. Go to your Google Drive.
3. Create a new folder.
4. Upload Excel file which needs to analyzed and the .ipynb colab notebook given in this repository inside the drive folder.
Important:  
The dataset must be in `.xlsx` format and must contain the exact column names listed above, as the compliance logic depends on these field names.
If column names differ, the code may not run correctly.
5. When you run the Drive mounting cell:
- A Google authentication window will appear.
- Select your Google account.
- Click **Allow Access**.
6. Update the Input File Path and Output Folder Path
7. Run All Cells and the output will be in the drive folder created for the same.

## OPTION 2: Deploy on Streamlit (Quick)

The app can be hosted online easily using **Streamlit Community Cloud**. 
Download the streamlit_app.py and requirements.txt files from this repository and add it in your newly created github repository.
1. Go to [https://streamlit.io/cloud](https://streamlit.io/cloud) and **sign in with GitHub**. 
2. Click **“New App” → Select GitHub**.  
3. Choose the newly created repository and the branch (usually `main`).  
4. Set the **main file path** as: streamlit_app.py
5. Ensure the **requirements file** is set as: requirements.txt
6. Click **Deploy**.  
Streamlit will automatically install all dependencies from `requirements.txt` and launch the app. Once deployed, you’ll get a public URL to access the app in your browser. The excel files can be uploaded in the streamlit frontend and then run the analysis to get the final zip file which can be donwloaded

