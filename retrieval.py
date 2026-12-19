"""Rank single sentences and adjacent pairs by token F1."""
from concepts import normalize


def retrieve(claim, sentences):
    query = set(normalize(claim).split()) - {"not"}
    candidates = []
    for i, sentence in enumerate(sentences):
        for width in (1, 2):
            if i + width > len(sentences):
                continue
            window = sentences[i:i + width]
            tokens = set(normalize(" ".join(window)).split()) - {"not"}
            overlap = len(query & tokens)
            if overlap:
                # Harmonic mean of claim coverage and evidence coverage.
                score = 2 * overlap / (len(query) + len(tokens))
                candidates.append((score, window))
    return sorted(candidates, key=lambda item: -item[0])
