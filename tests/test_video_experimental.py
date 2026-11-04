"""P1 arithmetic and bounded runtime adaptations; synthetic evidence only."""

import json
import shutil
import subprocess
from dataclasses import replace
from fractions import Fraction

import numpy as np
import pytest
from fastapi.testclient import TestClient
from support.diploma_inputs import audio_request, video_request, worker_request
from test_diploma_runtime import _config
from test_stage9_e2e import _post_api, _wait_for_result

from fakedetector.analyzers._video_experimental import (
    VideoRepeatedContentCorrespondenceAnalyzer,
    VideoTimingAnomalyAnalyzer,
    VideoVisualDiscontinuityAnalyzer,
    _block_descriptor,
    _distances,
)
from fakedetector.analyzers._worker import _execute_worker, _SpawnedWorkerRunner
from fakedetector.app import create_app
from fakedetector.domain import AnalyzerResult, AnalyzerStatus
from fakedetector.lifecycle._assessment import _ENSEMBLE_FAMILIES, _ensemble_response
from fakedetector.preprocessing._media_tools import select_dense_regions, select_timing_regions
from fakedetector.preprocessing._models import StreamTimingFacts, TimeBase, TimingRational
from fakedetector.preprocessing._requirements import _FORENSIC_POLICY

ANALYZERS = [
    VideoRepeatedContentCorrespondenceAnalyzer(),
    VideoVisualDiscontinuityAnalyzer(),
    VideoTimingAnomalyAnalyzer(),
]


def _frames(count=20):
    return np.broadcast_to(
        np.arange(count, dtype="u1")[:, None, None, None] * 10, (count, 9, 16, 3)
    ).copy()


def test_block_half_up_rounding_and_remainder_pixels():
    frame = np.zeros((9, 32, 3), dtype="u1")
    frame[:, 1::2] = 1
    assert np.all(_block_descriptor(frame) == 1)
    frame = np.full((19, 33, 3), 255, dtype="u1")
    frame[-1, -1] = 0
    actual = _block_descriptor(frame).reshape(9, 16, 3)
    assert np.all(actual[-1, -1] == 227)  # nine pixels, eight at 255, integer half-up
    assert actual[0, 0, 0] == 255


def test_distance_integer_oracles_and_full_range():
    a = np.zeros((4, 432), dtype=np.int64)
    b = np.full_like(a, 255)
    assert _distances(a, b) == (440640, 0, 0, 0)
    a[1::2] = 255
    b = 255 - a
    assert _distances(a, b) == (440640, 660960, 330480, 330480)


def test_vrc_dynamic_copy_and_distinct_control(tmp_path):
    frames = _frames()
    control = ANALYZERS[0].analyze(video_request(tmp_path, [frames]))
    assert control.raw_metrics["zero_descriptor_pairs"] == 0
    assert control.raw_metrics["minimum_color_pair"]["color_numerator"] > 0
    frames[12:16] = frames[2:6]
    positive = ANALYZERS[0].analyze(video_request(tmp_path, [frames]))
    assert positive.raw_metrics["dynamic_zero_descriptor_pairs"] >= 1
    assert positive.raw_metrics["minimum_color_pair"]["color_numerator"] == 0
    assert positive.raw_metrics["minimum_color_pair"]["delta_numerator"] == 0
    assert positive.candidate_findings == []


def test_vrc_static_zeros_are_not_excluded_or_declared_copy(tmp_path):
    result = ANALYZERS[0].analyze(video_request(tmp_path, [np.zeros((12, 9, 16, 3), dtype="u1")]))
    assert result.raw_metrics["zero_descriptor_pairs"] == result.raw_metrics["eligible_pairs"] == 10
    assert result.raw_metrics["dynamic_zero_descriptor_pairs"] == 0
    assert not result.candidate_findings


@pytest.mark.parametrize("count, pairs", [(3, 0), (4, 0), (8, 0), (9, 1), (32, 300)])
def test_vrc_group_pair_bounds(tmp_path, count, pairs):
    result = ANALYZERS[0].analyze(video_request(tmp_path, [_frames(count)]))
    assert result.raw_metrics["eligible_pairs"] == pairs
    assert result.raw_metrics["state"] == ("measured" if pairs else "insufficient_evidence")


def test_vrc_maximum_plan_all_pairs_and_bounded_response(tmp_path):
    request = video_request(tmp_path, [_frames(32)] * 3)
    result = ANALYZERS[0].analyze(request)
    assert result.raw_metrics["valid_groups"] == 87
    assert result.raw_metrics["eligible_pairs"] == 3423
    assert len(_execute_worker(worker_request(ANALYZERS[0], request))) < 65536


def test_visual_cut_and_static_control(tmp_path):
    pixels = np.zeros((10, 9, 16, 3), dtype="u1")
    control = ANALYZERS[1].analyze(video_request(tmp_path, [pixels]))
    assert control.raw_metrics["windows"][0]["transition"]["max"] == 0
    pixels[5:] = 255
    positive = ANALYZERS[1].analyze(
        video_request(tmp_path, [pixels], ticks=[np.arange(10) * 40 - 1000])
    )
    transition = positive.raw_metrics["windows"][0]["transition"]
    assert transition["max"] == 1
    assert transition["max_ordinals"] == [4, 5]
    assert transition["max_pts_ticks"] == [-840, -800]


def test_timing_cfr_vfr_duplicate_and_decrease(tmp_path):
    frames = _frames(12)
    control = ANALYZERS[2].analyze(video_request(tmp_path, [frames]))
    assert control.raw_metrics["windows"][0]["gap_deviation"]["max"] == 0
    ticks = [0, 40, 80, 80, 60, 200, 260, 280, 340, 360, 420, 440]
    result = ANALYZERS[2].analyze(video_request(tmp_path, [frames], ticks=[ticks]))
    row = result.raw_metrics["windows"][0]
    assert row["duplicate_pts_pairs"] == row["decreasing_pts_pairs"] == 1
    assert row["gap_ticks"] == [40, 40, 0, -20, 140, 60, 20, 60, 20, 60, 20]
    assert row["gap_deviation"]["max"] == 1
    assert result.candidate_findings == []
    nonpositive = (
        ANALYZERS[2]
        .analyze(video_request(tmp_path, [frames], ticks=[[100] * 12]))
        .raw_metrics["windows"][0]
    )
    assert nonpositive["positive_gap_median_ticks"] is None
    assert nonpositive["gap_deviation"]["count"] == 0
    assert nonpositive["gap_deviation"]["undefined_count"] == 11
    assert nonpositive["gap_deviation"]["max"] is None


def test_unknown_pts_never_bridged_and_bad_groups_preserved(tmp_path):
    masks = np.full(12, 5)
    masks[3] = 4
    request = video_request(tmp_path, [_frames(12)], masks=[masks])
    timing = ANALYZERS[2].analyze(request).raw_metrics["windows"][0]
    assert timing["missing_pts_frames"] == 1
    assert timing["observed_pairs"] == 9
    assert (
        ANALYZERS[1].analyze(request).raw_metrics["windows"][0]["transition"]["undefined_count"]
        == 2
    )
    assert ANALYZERS[0].analyze(request).raw_metrics["windows"][0]["undefined_group_starts"] == [
        0,
        1,
        2,
        3,
    ]


def test_timing_large_signed_ticks_without_int64_overflow(tmp_path):
    ticks = [(1 << 62) + i * 40 for i in range(12)]
    row = (
        ANALYZERS[2]
        .analyze(video_request(tmp_path, [_frames(12)], ticks=[ticks]))
        .raw_metrics["windows"][0]
    )
    assert row["gap_ticks"] == [40] * 11


@pytest.mark.parametrize("analyzer", ANALYZERS, ids=lambda a: a.analyzer_id)
def test_video_contract_determinism_spawn_and_failure(tmp_path, analyzer):
    request = video_request(tmp_path, [_frames(12)])
    assert analyzer.check_applicability(request).applicable
    result = analyzer.analyze(request)
    assert result == analyzer.analyze(request)
    assert result.score is None and not result.candidate_findings
    run = _SpawnedWorkerRunner().run(worker_request(analyzer, request), 15)
    response = json.loads(run.response)
    assert response["kind"] == "result"
    actual = AnalyzerResult.model_validate(response["result"])
    assert actual.status is AnalyzerStatus.COMPLETED
    assert actual.raw_metrics == result.raw_metrics
    assert not analyzer.check_applicability(audio_request(tmp_path, np.zeros(2048))).applicable
    assert (
        json.loads(_execute_worker(worker_request(analyzer, replace(request, metadata={}))))["kind"]
        == "analyzer_error"
    )
    request.artifacts[0].content._local_path.write_bytes(b"bad timing")
    assert (
        json.loads(_execute_worker(worker_request(analyzer, request)))["kind"] == "analyzer_error"
    )


@pytest.mark.parametrize("analyzer", ANALYZERS[:2], ids=lambda a: a.analyzer_id)
def test_video_small_geometry_not_applicable(tmp_path, analyzer):
    request = video_request(tmp_path, [np.zeros((12, 8, 15, 3), dtype="u1")])
    assert not analyzer.check_applicability(request).applicable
    response = json.loads(_execute_worker(worker_request(analyzer, request)))
    assert response["kind"] == "result"
    assert response["result"]["status"] == "not_applicable"


# Immutable first-party v1 raw reference, captured before video changes.
_V1_MEASUREMENT_REFERENCE = json.loads(r"""
{
  "source_git_head": "6bb1f87dc9899834a622ab897f7a94f5bce73069",
  "analyzer_version": "1.0.0",
  "raw_metrics": {
    "video_repeated_content_correspondence": {
      "profile": "VRC-DENSE-DIPLOMA-1",
      "state": "measured",
      "windows": [
        {
          "stream_index": 0,
          "region": 0,
          "frame_count": 20,
          "time_base": [
            1,
            1000
          ],
          "first_tick": 0,
          "last_tick": 760,
          "requested_ticks": [
            0,
            800
          ],
          "coverage": "envelope",
          "stop_reason": "dense_limits_or_eof",
          "undefined_group_starts": []
        }
      ],
      "valid_groups": 17,
      "eligible_pairs": 78,
      "excluded_pairs": 58,
      "zero_descriptor_pairs": 1,
      "dynamic_zero_descriptor_pairs": 1,
      "color": {
        "count": 78,
        "undefined_count": 0,
        "median": 0.20588235294117646,
        "p95": 0.5098039215686274,
        "max": 0.6274509803921569,
        "max_index": 11
      },
      "delta": {
        "count": 78,
        "undefined_count": 0,
        "median": 0.06535947712418301,
        "p95": 0.06535947712418301,
        "max": 0.13071895424836602,
        "max_index": 72
      },
      "minimum_color_pair": {
        "stream_index": 0,
        "a": {
          "region": 0,
          "start_ordinal": 2,
          "pts_ticks": [
            80,
            120,
            160,
            200
          ]
        },
        "b": {
          "region": 0,
          "start_ordinal": 12,
          "pts_ticks": [
            480,
            520,
            560,
            600
          ]
        },
        "color_numerator": 0,
        "delta_numerator": 0,
        "temporal_a_numerator": 12960,
        "temporal_b_numerator": 12960
      },
      "minimum_delta_pair": {
        "stream_index": 0,
        "a": {
          "region": 0,
          "start_ordinal": 0,
          "pts_ticks": [
            0,
            40,
            80,
            120
          ]
        },
        "b": {
          "region": 0,
          "start_ordinal": 5,
          "pts_ticks": [
            200,
            240,
            280,
            320
          ]
        },
        "color_numerator": 86400,
        "delta_numerator": 0,
        "temporal_a_numerator": 12960,
        "temporal_b_numerator": 12960
      },
      "denominators": {
        "color": 440640,
        "delta": 660960,
        "temporal": 330480
      }
    },
    "video_visual_discontinuity": {
      "profile": "VISUAL-DENSE-DIPLOMA-1",
      "state": "measured",
      "windows": [
        {
          "stream_index": 0,
          "region": 0,
          "frame_count": 20,
          "time_base": [
            1,
            1000
          ],
          "first_tick": 0,
          "last_tick": 760,
          "requested_ticks": [
            0,
            800
          ],
          "coverage": "envelope",
          "stop_reason": "dense_limits_or_eof",
          "transition": {
            "count": 19,
            "undefined_count": 0,
            "median": 0.0392156862745098,
            "p95": 0.43137254901960786,
            "max": 0.43137254901960786,
            "max_ordinals": [
              15,
              16
            ],
            "max_pts_ticks": [
              600,
              640
            ]
          }
        }
      ]
    },
    "video_timing_anomaly": {
      "profile": "TIMING-DENSE-DIPLOMA-1",
      "state": "measured",
      "windows": [
        {
          "stream_index": 0,
          "region": 0,
          "frame_count": 20,
          "time_base": [
            1,
            1000
          ],
          "first_tick": 0,
          "last_tick": 760,
          "requested_ticks": [
            0,
            800
          ],
          "coverage": "envelope",
          "stop_reason": "dense_limits_or_eof",
          "observed_pairs": 19,
          "missing_pts_frames": 0,
          "duplicate_pts_pairs": 0,
          "decreasing_pts_pairs": 0,
          "positive_gap_median_ticks": 40,
          "gap_deviation": {
            "count": 19,
            "undefined_count": 0,
            "median": 0.0,
            "p95": 0.0,
            "max": 0.0,
            "max_ordinals": [
              0,
              1
            ],
            "max_pts_ticks": [
              0,
              40
            ]
          },
          "gap_ticks": [
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40
          ]
        }
      ]
    }
  }
}
""")


def _coverage_stream(duration=60000, start=0):
    return StreamTimingFacts(
        stream_index=0,
        stream_kind="video",
        time_base=TimeBase(numerator=1, denominator=1000),
        start_tick=start,
        duration_ticks=duration,
        native_width=64,
        native_height=48,
    )


def _largest_gap(windows, duration):
    endpoints = [0, *(t for w in windows for t in (w.start, w.stop)), duration]
    return max(b - a for a, b in zip(endpoints[::2], endpoints[1::2], strict=True))


def test_minimax_reduces_worst_requested_gap_with_same_resource_envelope():
    facts = _coverage_stream()
    old, new = select_timing_regions(facts), select_dense_regions(facts)
    assert [(w.start, w.stop) for w in old] == [(0, 2000), (29000, 31000), (58000, 60000)]
    assert [(w.start, w.stop) for w in new] == [(13500, 15500), (29000, 31000), (44500, 46500)]
    assert _largest_gap(old, 60000) == 27000
    assert _largest_gap(new, 60000) == 13500
    assert sum(w.stop - w.start for w in old) == sum(w.stop - w.start for w in new) == 6000
    assert _FORENSIC_POLICY.dense_windows == 3 and _FORENSIC_POLICY.dense_frames == 32
    assert 3 * 32 * 640 * 360 * 3 < 64 * 2**20


@pytest.mark.parametrize("duration", [1, 100, 1999, 2000, 3000, 5999, 6000, 6001, 60000, 3600000])
def test_dense_schedule_short_long_deterministic_nonoverlap(duration):
    facts = _coverage_stream(duration)
    windows = select_dense_regions(facts)
    assert windows == select_dense_regions(facts)
    assert 1 <= len(windows) <= 3
    assert all(0 <= w.start < w.stop <= duration and w.stop - w.start <= 2000 for w in windows)
    assert all(a.stop <= b.start for a, b in zip(windows, windows[1:], strict=False))
    if duration <= 6000:
        assert windows[0].start == 0 and windows[-1].stop == duration
        assert all(a.stop == b.start for a, b in zip(windows, windows[1:], strict=False))


def test_unknown_duration_and_declared_start_do_not_create_observed_support():
    facts = _coverage_stream(None, None).model_copy(
        update={"declared_start": TimingRational(numerator=-3, denominator=2)}
    )
    assert [(w.start, w.stop) for w in select_dense_regions(facts)] == [(-1500, 500)]


def test_observed_support_is_not_requested_extent_or_analyzer_completeness(tmp_path):
    request = video_request(tmp_path, [_frames(12)] * 3)
    request = replace(
        request, metadata={**request.metadata, "dense_sampling_policy": "minimax_uncovered_gap/1"}
    )
    coverage = VideoVisualDiscontinuityAnalyzer().analyze(request).raw_metrics["temporal_coverage"]
    assert coverage["sampling_policy"] == "minimax_uncovered_gap/1"
    assert (
        coverage["decoded_frame_observation_count"] == coverage["unique_observed_pts_count"] == 36
    )
    assert coverage["unique_native_frame_count"] is None
    assert coverage["valid_increasing_pts_pair_count"] == 33
    assert coverage["observed_pair_envelope_span_seconds"] == pytest.approx(1.32)
    assert coverage["maximum_uncovered_pair_support_gap_seconds"] == pytest.approx(9.56)
    assert coverage["unobserved_pair_support_intervals_seconds"] == [
        [0.44, 5.0],
        [5.44, 10.0],
        [10.44, 20.0],
    ]
    assert coverage["exhaustive_native_frame_coverage"] is False


def test_missing_duplicate_decreasing_and_large_pts_remain_auditable(tmp_path):
    masks = np.full(12, 5)
    masks[3] = 4
    request = video_request(tmp_path, [_frames(12)], masks=[masks])
    coverage = VideoTimingAnomalyAnalyzer().analyze(request).raw_metrics["temporal_coverage"]
    assert coverage["missing_pts_count"] == 1
    assert coverage["valid_increasing_pts_pair_count"] == 9
    assert coverage["windows"][0]["observed_pts_ticks"][3] is None
    assert coverage["observed_pair_envelope_span_seconds"] == pytest.approx(0.36)
    assert [0.08, 0.16] in coverage["unobserved_pair_support_intervals_seconds"]
    request = video_request(tmp_path, [_frames(6)], ticks=[[0, 40, 80, 80, 60, 200]])
    coverage = VideoTimingAnomalyAnalyzer().analyze(request).raw_metrics["temporal_coverage"]
    assert coverage["nonincreasing_pts_pair_count"] == 2
    assert coverage["unique_observed_pts_count"] == 5
    request = video_request(
        tmp_path, [_frames(12)], ticks=[[(1 << 62) + i * 40 for i in range(12)]]
    )
    coverage = VideoTimingAnomalyAnalyzer().analyze(request).raw_metrics["temporal_coverage"]
    assert coverage["observed_pair_envelope_span_seconds"] == float(Fraction(440, 1000))
    assert coverage["maximum_uncovered_pair_support_gap_seconds"] is None


def test_same_observations_preserve_v1_metrics_and_heuristic_normalization(tmp_path):
    reference = _V1_MEASUREMENT_REFERENCE
    pixels = _frames(20)
    pixels[12:16] = pixels[2:6]
    request = video_request(tmp_path, [pixels])
    specs = {s.analyzer_id: s for f in _ENSEMBLE_FAMILIES for s in f.members}
    for cls in (
        VideoRepeatedContentCorrespondenceAnalyzer,
        VideoVisualDiscontinuityAnalyzer,
        VideoTimingAnomalyAnalyzer,
    ):
        result = cls().analyze(request)
        assert result.analyzer_version == "1.1.0"
        assert {
            k: v for k, v in result.raw_metrics.items() if k != "temporal_coverage"
        } == reference["raw_metrics"][cls.analyzer_id]
        old = result.model_copy(update={"analyzer_version": "1.0.0"})
        assert _ensemble_response(specs[cls.analyzer_id], result, ()) == _ensemble_response(
            specs[cls.analyzer_id], old, ()
        )
        with pytest.raises(ValueError, match="version"):
            _ensemble_response(
                specs[cls.analyzer_id], result.model_copy(update={"analyzer_version": "1.2.0"}), ()
            )


@pytest.mark.parametrize("cut,observed", [(0.5, False), (4.5, True), (10.0, True), (19.5, False)])
def test_synthetic_cut_support_from_real_decode_not_requested_windows(tmp_path, cut, observed):
    executable = shutil.which("ffmpeg")
    assert executable is not None
    source = tmp_path / "synthetic-cut.mp4"
    subprocess.run(
        [
            executable,
            "-v",
            "error",
            "-nostdin",
            "-f",
            "lavfi",
            "-i",
            f"color=c=black:s=64x48:r=10:d=20,drawbox=c=white:t=fill:enable='gte(t,{cut})'",
            "-c:v",
            "libx264",
            "-g",
            "10",
            "-pix_fmt",
            "yuv420p",
            str(source),
        ],
        check=True,
        capture_output=True,
        timeout=20,
    )
    config = _config(tmp_path)
    config.analyzers.video.enabled = ["video_visual_discontinuity"]
    with TestClient(create_app(config)) as client:
        response = _post_api(client, "synthetic-cut.mp4", "video/mp4", source.read_bytes())
        assert response.status_code == 202
        result = _wait_for_result(client, response.json()["analysis_id"], timeout_seconds=45)
    assert result["status"] == "completed", result
    assert result["completeness"]["coverage_ratio"] == 1.0
    analyzer = result["analyzers"][0]
    metrics = analyzer["raw_metrics"]
    coverage = metrics["temporal_coverage"]
    assert coverage["source_duration_seconds"] == 20
    assert len(coverage["windows"]) == 3
    assert 0 < coverage["observed_pair_envelope_span_seconds"] < 6
    assert coverage["maximum_uncovered_pair_support_gap_seconds"] < 7
    assert coverage["exhaustive_native_frame_coverage"] is False
    examined = False
    for window in coverage["windows"]:
        base = Fraction(*window["time_base"])
        pts = window["observed_pts_ticks"]
        examined |= any(
            left * base < cut <= right * base for left, right in zip(pts, pts[1:], strict=False)
        )
    assert examined is observed
    maximum = max(w["transition"]["max"] for w in metrics["windows"])
    assert maximum == pytest.approx(1.0 if observed else 0.0)
    assert analyzer["candidate_findings"] == []
