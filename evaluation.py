
def precision_at_k(retrieved_ids, relevant_ids, k):
    retrieved = retrieved_ids[:k]
    if not retrieved:
        return 0.0
    relevant = set(relevant_ids)
    return sum(1 for x in retrieved if x in relevant) / len(retrieved)

def recall_at_k(retrieved_ids, relevant_ids, k):
    if not relevant_ids:
        return 0.0
    relevant = set(relevant_ids)
    return sum(1 for x in retrieved_ids[:k] if x in relevant) / len(relevant)

def f1_at_k(retrieved_ids, relevant_ids, k):
    precision = precision_at_k(retrieved_ids, relevant_ids, k)
    recall = recall_at_k(retrieved_ids, relevant_ids, k)
    if precision + recall == 0:
        return 0.0
    return 2 * (precision * recall) / (precision + recall)
