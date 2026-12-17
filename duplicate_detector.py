
# GrievanceAI - Duplicate Complaint Detection

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def detect_duplicates(new_complaint, existing_complaints):

    complaints = [new_complaint] + existing_complaints

    vectorizer = TfidfVectorizer()

    vectors = vectorizer.fit_transform(complaints)

    similarity_scores = cosine_similarity(
        vectors[0:1],
        vectors[1:]
    )[0]

    results = []

    for i, score in enumerate(similarity_scores):

        if score >= 0.60:
            results.append({
                "complaint": existing_complaints[i],
                "similarity": round(score * 100, 2)
            })

    return results


# Test the duplicate detection

if __name__ == "__main__":

    existing_complaints = [
        "There is no water supply in our street",
        "Street lights are not working",
        "Garbage is not collected in our area",
        "Road has many potholes"
    ]

    new_complaint = "Water supply is not available in our street"

    print("GRIEVANCEAI - DUPLICATE DETECTION")
    print("---------------------------------")

    print("\nNew Complaint:")
    print(new_complaint)

    duplicates = detect_duplicates(
        new_complaint,
        existing_complaints
    )

    if duplicates:

        print("\nSimilar complaints found:")

        for item in duplicates:
            print("\nComplaint:", item["complaint"])
            print("Similarity:", item["similarity"], "%")

    else:
        print("\nNo similar complaints found.")

    print("\nDuplicate Detection Module Ready!")
