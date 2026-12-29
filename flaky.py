def detect_flaky(results):
    """Find tests that both passed and failed on the same commit.

    `results` is a list of dictionaries with the keys
    "name", "commit_sha" and "status".
    """
    # Step 1: for every (test, commit) pair, collect which statuses we saw.
    statuses_seen = {}
    for result in results:
        if result["status"] not in ("passed", "failed"):
            continue  # skipped tests tell us nothing
        key = (result["name"], result["commit_sha"])
        statuses_seen.setdefault(key, set()).add(result["status"])

    # Step 2: count, per test, on how many commits it gave both answers.
    flaky_counts = {}
    for (name, commit_sha), statuses in statuses_seen.items():
        if statuses == {"passed", "failed"}:
            flaky_counts[name] = flaky_counts.get(name, 0) + 1

    # Step 3: build the answer, most unstable test first.
    flaky = [
        {"name": name, "flaky_commits": count}
        for name, count in flaky_counts.items()
    ]
    flaky.sort(key=lambda item: (-item["flaky_commits"], item["name"]))
    return flaky