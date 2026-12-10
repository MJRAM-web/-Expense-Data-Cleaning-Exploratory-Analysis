import numpy as np

study_hours = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0])
quiz_marks = np.array([42, 48, 55, 62, 68, 74, 81, 88])

print("Walkthrough recreation - visible LMS example data")
print("Study hours:", study_hours.tolist())
print("Quiz marks:", quiz_marks.tolist())
print("Study hours mean:", np.mean(study_hours))
print("Study hours median:", np.median(study_hours))
print("Study hours population variance:", np.var(study_hours, ddof=0))
print("Study hours sample variance:", np.var(study_hours, ddof=1))
print("Quiz marks mean:", np.mean(quiz_marks))
print("Dot product:", np.dot(study_hours, quiz_marks))
print("Sample covariance:", np.cov(study_hours, quiz_marks, ddof=1)[0, 1])
print("Correlation:", np.corrcoef(study_hours, quiz_marks)[0, 1])
