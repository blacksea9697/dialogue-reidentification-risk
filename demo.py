"""Replay three pre-labelled synthetic turns for one fictional speaker."""

from ipp_score import IPP_THETA, compute_ipp_score


# Labels are supplied by hand. This demo does not extract them from the text.
TURNS = (
    ("가람시에 살아요.", "LOCATION"),
    ("직업은 사서예요.", "OCCUPATION"),
    ("올해 서른두 살이에요.", "AGE"),
)


def replay():
    """Recompute the score as each new attribute becomes active."""
    active = set()
    for turn, (utterance, label) in enumerate(TURNS, start=1):
        active.add(label)
        yield turn, utterance, label, compute_ipp_score(active)


if __name__ == "__main__":
    print(f"RULE_A | IPP > {IPP_THETA:.1f}")
    for turn, utterance, label, result in replay():
        status = "경보" if result.is_danger else "경보 없음"
        print(f"{turn}턴  {utterance}  [{label}]")
        print(f"     IPP {result.score:.1f} ({result.explanation})  {status}")
