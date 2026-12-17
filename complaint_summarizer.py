
# GrievanceAI - Complaint Summarization

import re

def summarize_complaint(complaint):

    # Remove extra spaces
    text = re.sub(r"\s+", " ", complaint).strip()

    # Split complaint into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)

    # Remove empty sentences
    sentences = [s for s in sentences if s.strip()]

    # If complaint is short, return as it is
    if len(text.split()) <= 15:
        return text

    # Select the first two sentences
    summary = " ".join(sentences[:2])

    # Limit summary length
    words = summary.split()

    if len(words) > 30:
        summary = " ".join(words[:30]) + "..."

    return summary


# Test the summarization module

if __name__ == "__main__":

    complaint = (
        "There has been no proper water supply in our street "
        "for the past five days. Many families are facing "
        "difficulties because drinking water is unavailable. "
        "We request the water department to investigate "
        "and resolve this issue as soon as possible."
    )

    print("GRIEVANCEAI - COMPLAINT SUMMARIZER")
    print("----------------------------------")

    print("\nOriginal Complaint:")
    print(complaint)

    print("\nGenerated Summary:")
    print(summarize_complaint(complaint))

    print("\nSummarization Module Ready!")
