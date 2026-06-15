# Text Analytics for News Classification

## Project Overview

This project is a machine learning-based text analytics system designed to classify news articles as genuine or fake. The objective is to analyze textual content, extract meaningful patterns, and support automated misinformation detection using Natural Language Processing (NLP) techniques.

The system processes raw news articles, converts unstructured text into numerical features, and applies machine learning algorithms to generate classification predictions.

---

## Business Problem

The rapid spread of misinformation through online platforms has created challenges for individuals and organizations attempting to verify information sources.

This project aims to:

* Analyze large collections of news articles
* Identify linguistic patterns associated with misinformation
* Automate authenticity assessment
* Support informed decision-making through text analytics

---

## Dataset Description

The dataset consists of thousands of news articles labeled as either genuine or fake.

Data includes:

* News Headlines
* Article Content
* Classification Labels

The dataset was used to train and evaluate machine learning models for text classification tasks.

---

## Data Preparation

Several preprocessing techniques were applied to improve data quality:

* Removal of duplicate records
* Text normalization
* Lowercase conversion
* Removal of punctuation
* Stop-word filtering
* Handling encoding inconsistencies
* Removal of HTML artifacts

These preprocessing steps improved the quality and consistency of textual information before feature extraction.

---

## Exploratory Data Analysis

Exploratory analysis was conducted to understand:

* Distribution of fake and genuine news articles
* Text length patterns
* Word frequency trends
* Common terms across different categories

Insights from EDA helped improve feature engineering and model performance.

---

## Feature Engineering

The project utilizes:

* Natural Language Processing (NLP)
* TF-IDF Vectorization
* Text Tokenization

TF-IDF was used to transform unstructured text into numerical features suitable for machine learning algorithms.

---

## Machine Learning Pipeline

The following workflow was implemented:

1. Data Collection
2. Data Cleaning
3. Text Preprocessing
4. Feature Extraction using TF-IDF
5. Model Training
6. Model Evaluation
7. Prediction Generation

---

## Results

* Processed 40,000+ news articles
* Removed duplicate and inconsistent records
* Generated numerical features using TF-IDF
* Achieved approximately 96% classification accuracy
* Evaluated performance using Precision, Recall, and F1-Score

---

## Technology Stack

### Programming Language

* Python

### Libraries

* Pandas
* NumPy
* Scikit-learn
* NLTK
* Matplotlib

### Framework

* Streamlit

### Machine Learning

* Logistic Regression
* TF-IDF Vectorizer

---

## Project Structure

README.md

app.py

fake_news_detector.py

model.pkl

vectorizer.pkl

test_model.py

requirements.txt

---

## Key Skills Demonstrated

* Text Analytics
* Data Cleaning
* Natural Language Processing
* Feature Engineering
* Machine Learning
* Data Interpretation
* Model Evaluation
* Data Visualization

---

## Future Enhancements

* Real-time news verification
* Multi-language support
* Advanced transformer-based models
* News source credibility scoring
* Explainable AI integration

---

## Author

Khushi Kharb

MCA (Artificial Intelligence & Machine Learning)

Aspiring Data Analyst | SQL | Python | Power BI | Tableau
