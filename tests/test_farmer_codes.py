from harvestiq.farmer_codes import make_farmer_codes


def test_codes_are_f001_style_and_repeat_source_ids_match():
    assert make_farmer_codes(["F9", "F10", "F9"]) == ["F001", "F002", "F001"]


def test_missing_source_code_gets_distinct_reviewable_code():
    codes = make_farmer_codes(["", None, "F9"])
    assert codes == ["F001", "F002", "F003"]
    assert all(code.startswith("F") for code in codes)


def test_empty_input():
    assert make_farmer_codes([]) == []
