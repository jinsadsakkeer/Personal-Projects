"""Sort civic complaints written in Malayalam or English into departments."""
import sys
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

DATA = {
    "electricity": ["വൈദ്യുതി ഇല്ല", "കറണ്ട് പോയി", "ട്രാൻസ്ഫോർമർ കേടായി", "വൈദ്യുതി ബിൽ കൂടുതലാണ്",
                    "power cut in our area", "electric line is broken"],
    "water": ["വെള്ളം വരുന്നില്ല", "പൈപ്പ് പൊട്ടി", "കുടിവെള്ളം മലിനമാണ്", "ടാപ്പിൽ വെള്ളമില്ല",
              "no water supply", "water pipe is leaking"],
    "roads": ["റോഡിൽ വലിയ കുഴികൾ", "റോഡ് തകർന്നു", "പാലം അപകടത്തിലാണ്", "റോഡ് ടാർ ചെയ്യണം",
              "pothole on the road", "road is damaged"],
    "waste": ["മാലിന്യം കൂടിക്കിടക്കുന്നു", "ചവറ് എടുത്തിട്ടില്ല", "മാലിന്യം വലിച്ചെറിയുന്നു", "ചവറ്റുകുട്ട നിറഞ്ഞു",
              "garbage not collected", "waste dumped near school"],
}

model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)),  # character pieces suit Malayalam word endings
    LogisticRegression(C=10),
).fit([t for v in DATA.values() for t in v], [k for k, v in DATA.items() for _ in v])

def classify(text, threshold=0.4):
    probs = model.predict_proba([text])[0]
    best = probs.argmax()
    label = model.classes_[best] if probs[best] >= threshold else "needs manual review"
    return label, round(float(probs[best]), 2)

if __name__ == "__main__":
    print(classify(" ".join(sys.argv[1:]) or "ഞങ്ങളുടെ വീട്ടിൽ വെള്ളം വരുന്നില്ല"))
