def get_pair_counts(token_ids: list[int]) -> dict[tuple[int, int], int]:
    pair_counts = {}
    for pair in zip(token_ids, token_ids[1:]):
        pair_counts[pair] = pair_counts.get(pair, 0) + 1
    return pair_counts


def merge_pair(
    token_ids: list[int], target_pair: tuple[int, int], new_token_id: int
) -> list[int]:
    merged_ids = []
    i = 0
    while i < len(token_ids):
        if (
            i < len(token_ids) - 1
            and (token_ids[i], token_ids[i + 1]) == target_pair
        ):
            merged_ids.append(new_token_id)
            i += 2
        else:
            merged_ids.append(token_ids[i])
            i += 1
    return merged_ids


def main() -> None:

    corpus = "banana bandana banana"

    unique_chars = sorted(set(corpus))  # [' ', 'a', 'b', 'd', 'n']
    vocabulary: dict[int, str] = {idx: ch for idx, ch in enumerate(unique_chars)}
    char_to_id: dict[str, int] = {ch: idx for idx, ch in vocabulary.items()}

    corpus_token_ids = [char_to_id[ch] for ch in corpus]
    merge_rules: dict[tuple[int, int], int] = {}

    print("Initial vocabulary:", vocabulary)

    num_merges = 4
    for step in range(num_merges):
        print('\n------------\n')
        print("Corpus:", [vocabulary[n] for n in corpus_token_ids])
        pair_counts = get_pair_counts(corpus_token_ids)

        print("Counts:", {(vocabulary[k[0]], vocabulary[k[1]]): v for k, v in pair_counts.items()})
        if not pair_counts:
            break

        most_frequent_pair = max(pair_counts, key=pair_counts.get)
        print("Most Frequent:", (vocabulary[most_frequent_pair[0]], (vocabulary[most_frequent_pair[1]])))
        new_token_id = len(vocabulary)

        vocabulary[new_token_id] = (
            vocabulary[most_frequent_pair[0]] + vocabulary[most_frequent_pair[1]]
        )
        print("New vocabulary:", vocabulary)

        merge_rules[most_frequent_pair] = new_token_id
        corpus_token_ids = merge_pair(
            corpus_token_ids, most_frequent_pair, new_token_id
        )

    print('\n------------\n')
    print("Final vocabulary:", vocabulary)
