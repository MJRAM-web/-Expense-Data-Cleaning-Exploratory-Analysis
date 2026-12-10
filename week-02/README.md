# Week 02 – Study-Time Statistics for Machine Learning

## Project overview
A Python practical using NumPy, Pandas and Matplotlib to calculate descriptive statistics, dot products, covariance/correlation, compare gradient descent learning rates, and test an outlier and a constant vector.

## Files
- main.py — independent practical implementation.
- walkthrough/ — provisional recreation using the paired example shown in the LMS instructions.
- outputs/results.txt — actual program output and interpretations.
- outputs/descriptive_statistics.csv — statistics for both lists.
- outputs/loss_history.csv — loss values for both learning rates at every iteration (generated when the script runs).
- outputs/loss_comparison.png — labelled loss-versus-iteration plot (generated when the script runs).
- tests/test_week02.py and tests/test_results.txt — tests and saved test evidence.
- requirements.txt — required Python packages.

## Data provenance
The eight paired values are a self-created synthetic educational example using the sample values explicitly shown in the Week 02 LMS instructions. No external dataset or real student records were used.

## Setup and execution
From this week-02 folder:

    python -m pip install -r requirements.txt
    python main.py

Run the walkthrough recreation:

    python walkthrough/walkthrough.py

Run tests:

    python -m unittest discover -s tests -v

## Methods and conventions
- Population variance and standard deviation use ddof=0 (divide by n).
- Sample variance and standard deviation use ddof=1 (divide by n-1).
- Covariance is sample covariance (ddof=1).
- The gradient-descent model is simple linear regression with standardized study hours and mean squared error. Learning rates 0.01 and 0.1 each run for 500 iterations.
- Small-vector dot product: [1, 2, 3] dot [4, 5, 6].
- Outlier experiment: replace 5.0 study hours with 25.0.
- Constant-vector test: eight values of 5; correlation is safely treated as undefined because standard deviation is zero.

## Key observations
- Study hours and quiz marks show a strong positive association in this synthetic sample; correlation is not proof of causation.
- Learning rate 0.1 reduces loss faster at the beginning; both rates approach the same minimum after 500 iterations.
- Replacing 5 study hours with 25 increases the mean from 2.8125 to 5.3125 and population variance from 1.5586 to 56.2461; median stays 2.75.
- The constant vector has zero standard deviation, so its Pearson correlation is undefined.

## Limitations and Sheet 3 verification
This is a small synthetic example and does not establish a real-world relationship between study time and quiz marks.

The LMS asks for the exact Sheet 3 Hands-On Code Walkthrough using its supplied inputs. Sheet 3 was not provided in this conversation. The walkthrough folder therefore contains a runnable recreation using the example values visible in the LMS prompt, but it cannot be described as a verified reproduction of unseen Sheet 3 code. Compare with Sheet 3 before claiming that exact criterion is fully verified.
