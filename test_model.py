import pickle
import numpy as np

# Load models
model = pickle.load(open("model.pkl", "rb"))
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))

# Test prediction
test_text = "This is a test news article about politics and current events."
data = vectorizer.transform([test_text])
prediction = model.predict(data)
decision_scores = model.decision_function(data)[0]

print(f"Test Text: {test_text}")
print(f"Prediction: {prediction[0]}")
print(f"Decision Score: {decision_scores}")

# Test confidence calculation
if prediction[0] == "REAL":
    confidence = min(0.5 + (decision_scores / 2), 0.95)
else:
    confidence = min(0.5 - (decision_scores / 2), 0.95)

confidence = max(confidence, 0.05)
print(f"Confidence: {confidence:.2%}")