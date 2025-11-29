import math


def calculate_idf(n: int, document_frequency: int) -> float:
    if document_frequency == 0:
        return 0.0
    return math.log10(n / document_frequency)


def calculate_tf(term_frequency: int) -> float:
    if term_frequency == 0:
        return 0.0
    return 1 + math.log10(term_frequency)


def calculate_tfidf(n: int, tf: int, df: int) -> float:
    tf_score = calculate_tf(tf)
    idf_score = calculate_idf(n, df)
    return tf_score * idf_score


def l2_norm(frequencies):
    total = 0
    for freq in frequencies:
        total += freq**2
    return math.sqrt(total)
