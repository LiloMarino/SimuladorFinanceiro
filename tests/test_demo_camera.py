import pytest

from scripts.demo.camera import (
    MAX_ZOOM,
    MERGE_GAP,
    SAME_VIEW_GAP,
    ZOOM_OUT,
    Action,
    Rect,
    group_shots,
    keyframes,
    view_at,
)

VIEWPORT = Rect(0, 0, 1600, 900)
BUTTON = Rect(1400, 820, 180, 40)


def sample(frames, start: float, end: float, step: float = 0.05):
    moment = start
    while moment <= end:
        yield moment, view_at(frames, moment)
        moment += step


def test_actions_close_in_time_share_a_shot():
    actions = [Action(1.0, BUTTON), Action(1.0 + MERGE_GAP, BUTTON)]
    assert len(group_shots(actions, VIEWPORT)) == 1


def test_actions_far_apart_get_their_own_shots():
    actions = [Action(1.0, BUTTON), Action(1.1 + SAME_VIEW_GAP, BUTTON)]
    assert len(group_shots(actions, VIEWPORT)) == 2


def test_the_same_framing_holds_one_shot_through_a_longer_pause():
    actions = [Action(1.0, BUTTON), Action(1.0 + SAME_VIEW_GAP, BUTTON)]
    frames = keyframes(actions, VIEWPORT)
    assert len(group_shots(actions, VIEWPORT)) == 1
    assert all(
        view == view_at(frames, 1.0) for _, view in sample(frames, 1.0, SAME_VIEW_GAP)
    )


def test_different_framings_after_the_merge_gap_get_their_own_shots():
    corner = Rect(100, 100, 120, 40)
    actions = [Action(1.0, BUTTON), Action(1.1 + MERGE_GAP, corner)]
    assert len(group_shots(actions, VIEWPORT)) == 2


def test_close_actions_too_far_apart_to_zoom_together_keep_their_zooms():
    corner = Rect(0, 0, 120, 40)
    frames = keyframes([Action(2.0, corner), Action(3.0, BUTTON)], VIEWPORT)
    assert view_at(frames, 2.0).width < VIEWPORT.width
    assert view_at(frames, 3.0).width < VIEWPORT.width


def test_a_framed_target_is_shown_whole_with_a_small_margin():
    dialog = Rect(500, 150, 600, 600)
    view = view_at(keyframes([Action(2.0, dialog, padding=24)], VIEWPORT), 2.0)
    assert view.width < VIEWPORT.width
    assert view.x <= dialog.x and view.right >= dialog.right
    assert view.y <= dialog.y and view.bottom >= dialog.bottom


def test_view_stays_inside_the_screen_with_the_screen_proportion():
    frames = keyframes([Action(2.0, BUTTON), Action(6.0, Rect(0, 0, 50, 30))], VIEWPORT)
    for _, view in sample(frames, 0, 10):
        assert view.x >= -1e-6
        assert view.y >= -1e-6
        assert view.right <= VIEWPORT.width + 1e-6
        assert view.bottom <= VIEWPORT.height + 1e-6
        assert view.width / view.height == pytest.approx(16 / 9)


def test_zoom_never_passes_the_limit():
    frames = keyframes([Action(2.0, Rect(800, 450, 4, 4))], VIEWPORT)
    for _, view in sample(frames, 0, 5):
        assert VIEWPORT.width / view.width <= MAX_ZOOM + 1e-6


def test_camera_is_zoomed_at_the_click_and_back_to_full_screen_after():
    frames = keyframes([Action(2.0, BUTTON)], VIEWPORT)
    assert view_at(frames, 0.0) == VIEWPORT
    assert view_at(frames, 2.0).width < VIEWPORT.width
    assert view_at(frames, 10.0) == VIEWPORT


def test_wide_element_gets_no_zoom():
    frames = keyframes([Action(2.0, Rect(0, 0, 1500, 800))], VIEWPORT)
    assert view_at(frames, 2.0) == VIEWPORT


def test_close_shots_pan_without_passing_through_full_screen():
    second = Rect(100, 100, 120, 40)
    frames = keyframes([Action(2.0, BUTTON), Action(4.0, second)], VIEWPORT)
    assert all(view != VIEWPORT for _, view in sample(frames, 2.0, 4.0))


def test_a_click_that_closes_its_target_starts_leaving_right_away():
    frames = keyframes([Action(2.0, BUTTON, hold=0)], VIEWPORT)
    assert view_at(frames, 2.0 + ZOOM_OUT) == VIEWPORT
