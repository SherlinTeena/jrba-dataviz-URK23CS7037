
import pytest

import viz_utils


def test_hex_to_rgb():
    assert viz_utils.hex_to_rgb("#E69F00") == (230, 159, 0)


def test_rgb_to_hex():
    assert viz_utils.rgb_to_hex((230, 159, 0)) == "#E69F00"


def test_format_inr():
    assert viz_utils.format_inr(1234567) == "₹12,34,567"


def test_nice_ceiling():
    assert viz_utils.nice_ceiling(87) == 100


def test_pct_share():
    assert viz_utils.pct_share([1, 1, 2]) == [25.0, 25.0, 50.0]


def test_moving_average():
    assert viz_utils.moving_average([1, 2, 3, 4], window=2) == [
        None, 1.5, 2.5, 3.5
    ]


def test_scale_colour():
    assert viz_utils.scale_colour(0, 0, 100) == "#FFFFFF"
def test_hex_to_rgb_short():
    assert viz_utils.hex_to_rgb("#fff") == (255, 255, 255)


def test_hex_to_rgb_without_hash():
    assert viz_utils.hex_to_rgb("000000") == (0, 0, 0)


def test_format_inr_negative():
    assert viz_utils.format_inr(-1500) == "-₹1,500"


def test_nice_ceiling_already_nice():
    assert viz_utils.nice_ceiling(250) == 250


def test_pct_share_zero_total():
    with pytest.raises(ValueError):
        viz_utils.pct_share([0, 0, 0])


def test_moving_average_window_one():
    assert viz_utils.moving_average([2, 4, 6], window=1) == [
        2.0, 4.0, 6.0
    ]


def test_scale_colour_minimum():
    assert viz_utils.scale_colour(0, 0, 100) == "#FFFFFF"


def test_scale_colour_maximum():
    assert viz_utils.scale_colour(100, 0, 100) == "#0072B2"


def test_scale_colour_clamping():
    assert viz_utils.scale_colour(150, 0, 100) == "#0072B2"
