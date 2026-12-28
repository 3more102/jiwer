import jiwer

ref = ["sub", "sub", "sub", "sub", "sub", "this was", "del", "hit"]
hyp = ["bus", "bus", "bus", "usb", "bsu", "this was ins", "", "hit"]


def test_count_word_errors():
    correct = """=== SUBSTITUTIONS ===
sub --> bus = 3x
sub --> usb = 1x
sub --> bsu = 1x

=== INSERTIONS ===
ins = 1x

=== DELETIONS ===
del = 1x"""
    actual = jiwer.visualize_error_counts(jiwer.process_words(ref, hyp))
    assert correct == actual


def test_count_char_errors():
    correct = """=== SUBSTITUTIONS ===
s --> b = 3x
b --> s = 3x

=== INSERTIONS ===
u    = 1x
b    = 1x
 ins = 1x

=== DELETIONS ===
u   = 1x
b   = 1x
del = 1x"""

    actual = jiwer.visualize_error_counts(jiwer.process_characters(ref, hyp))
    assert actual == correct


def test_top_k():
    correct = """=== SUBSTITUTIONS ===
sub --> bus = 3x

=== INSERTIONS ===
ins = 1x

=== DELETIONS ===
del = 1x"""
    actual = jiwer.visualize_error_counts(jiwer.process_words(ref, hyp), top_k=1)
    assert correct == actual


def test_show_selective():
    no_sub = jiwer.visualize_error_counts(
        jiwer.process_words(ref, hyp), show_substitutions=False
    )
    no_ins = jiwer.visualize_error_counts(
        jiwer.process_words(ref, hyp), show_insertions=False
    )
    no_del = jiwer.visualize_error_counts(
        jiwer.process_words(ref, hyp), show_deletions=False
    )

    sub = "=== SUBSTITUTIONS ==="
    ins = "=== INSERTIONS ==="
    del_ = "=== DELETIONS ==="

    assert sub not in no_sub and ins in no_sub and del_ in no_sub
    assert sub in no_ins and ins not in no_ins and del_ in no_ins
    assert sub in no_del and ins in no_del and del_ not in no_del


def test_top_k_zero_hides_nonempty_word_and_character_errors():
    for process in (jiwer.process_words, jiwer.process_characters):
        errors = process(ref, hyp)
        actual = jiwer.visualize_error_counts(errors, top_k=0)
        assert actual == (
            "=== SUBSTITUTIONS ===\nnone shown\n"
            "=== INSERTIONS ===\nnone shown\n"
            "=== DELETIONS ===\nnone shown"
        )
        # Suppressed rows must not modify the underlying error counts.
        assert all(jiwer.collect_error_counts(errors))


def test_top_k_zero_distinguishes_absent_errors():
    actual = jiwer.visualize_error_counts(
        jiwer.process_words("one", "two"), top_k=0
    )
    assert actual == (
        "=== SUBSTITUTIONS ===\nnone shown\n"
        "=== INSERTIONS ===\nnone\n"
        "=== DELETIONS ===\nnone"
    )


def test_top_k_negative_rejected_even_without_errors():
    import pytest

    for output in (
        jiwer.process_words("same", "same"),
        jiwer.process_words(ref, hyp),
    ):
        with pytest.raises(ValueError, match="top_k must be non-negative"):
            jiwer.visualize_error_counts(output, top_k=-1)
