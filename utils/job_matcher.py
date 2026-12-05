import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def match_jobs(resume_text, jobs_file):
    jobs = pd.read_csv(jobs_file)

    jobs["combined_text"] = (
        jobs["title"] + " " +
        jobs["skills"] + " " +
        jobs["description"]
    )

    documents = [resume_text] + jobs["combined_text"].tolist()

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(documents)

    similarity_scores = cosine_similarity(
        vectors[0:1],
        vectors[1:]
    )[0]

    jobs["match_score"] = similarity_scores * 100

    jobs = jobs.sort_values(
        by="match_score",
        ascending=False
    )

    return jobs
