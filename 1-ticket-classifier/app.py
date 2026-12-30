"""Route IT support tickets to a category with scikit-learn."""
import sys
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

DATA = {
 "network": ["wifi not connecting","internet is very slow","vpn keeps disconnecting","cannot reach the shared drive over network","router is down","no network on my laptop"],
 "account": ["forgot my password","account is locked","need access to the finance folder","cannot sign in to email","reset my login","new user needs an account"],
 "hardware": ["printer is not printing","laptop screen is broken","keyboard keys not working","mouse stopped moving","computer will not power on","monitor shows no display"],
 "software": ["excel crashes on opening","application shows an error","please install the accounting software","update failed","outlook freezes","program closes unexpectedly"],
}

def train():
    x = [t for v in DATA.values() for t in v]
    y = [k for k, v in DATA.items() for _ in v]
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(C=10)).fit(x, y)

if __name__ == "__main__":
    print(train().predict([" ".join(sys.argv[1:]) or "my password expired"])[0])
