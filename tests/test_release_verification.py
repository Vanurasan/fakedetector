"""Fast regression tests for product release verification."""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from functools import partial
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

import pytest

_ROOT = Path(__file__).resolve().parents[1]
_SCRIPT = _ROOT / "scripts" / "verify_release.py"


def _load_release_gate() -> ModuleType:
    scripts_directory = str(_SCRIPT.parent)
    if scripts_directory not in sys.path:
        sys.path.insert(0, scripts_directory)
    spec = importlib.util.spec_from_file_location("release_release_gate", _SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def release_gate() -> ModuleType:
    return _load_release_gate()


def test_sha256_file_hashes_exact_bytes(tmp_path: Path, common: ModuleType) -> None:
    path = tmp_path / "artifact.bin"
    payload = b"release-artifact\x00\xff"
    path.write_bytes(payload)

    assert common._sha256_file(path) == hashlib.sha256(payload).hexdigest()


def test_certification_decision_is_strict_by_default(build: ModuleType, common: ModuleType) -> None:
    strict = build._certification_state(development=False, source_status=[])

    assert strict == {
        "certification_mode": "strict",
        "source_tree_clean": True,
        "certified": True,
    }
    with pytest.raises(common.ReleaseVerificationError, match="clean"):
        build._certification_state(
            development=False,
            source_status=[" M scripts/verify_release.py"],
        )


def test_development_mode_is_explicitly_non_certifying(build: ModuleType) -> None:
    state = build._certification_state(
        development=True,
        source_status=["?? tests/test_release_verification.py"],
    )

    assert state == {
        "certification_mode": "development",
        "source_tree_clean": False,
        "certified": False,
    }


def test_supported_host_accepts_windows_11_x64_python_312(
    build: ModuleType,
) -> None:
    build._validate_supported_host(
        platform_name="win32",
        machine="AMD64",
        python_version=(3, 12),
        windows_major=10,
        windows_build=22000,
        windows_product_type=1,
    )


@pytest.mark.parametrize(
    (
        "machine",
        "python_version",
        "windows_major",
        "windows_build",
        "windows_product_type",
    ),
    [
        ("AMD64", (3, 12), 10, 19045, 1),
        ("ARM64", (3, 12), 10, 22631, 1),
        ("AMD64", (3, 11), 10, 22631, 1),
        ("AMD64", (3, 12), 6, 22631, 1),
        ("AMD64", (3, 12), 10, 22631, 2),
    ],
)
def test_supported_host_rejects_unsupported_windows_matrix(
    build: ModuleType,
    common: ModuleType,
    machine: str,
    python_version: tuple[int, int],
    windows_major: int,
    windows_build: int,
    windows_product_type: int,
) -> None:
    with pytest.raises(common.ReleaseVerificationError, match="Windows 11 x64"):
        build._validate_supported_host(
            platform_name="win32",
            machine=machine,
            python_version=python_version,
            windows_major=windows_major,
            windows_build=windows_build,
            windows_product_type=windows_product_type,
        )


def test_supported_host_rejects_server_despite_high_windows_build(
    build: ModuleType,
    common: ModuleType,
) -> None:
    with pytest.raises(common.ReleaseVerificationError, match="workstation"):
        build._validate_supported_host(
            platform_name="win32",
            machine="AMD64",
            python_version=(3, 12),
            windows_major=10,
            windows_build=26100,
            windows_product_type=3,
        )


def test_graceful_exit_code_accepts_observed_windows_ctrl_break_code(
    server: ModuleType,
) -> None:
    server._validate_graceful_exit_code(
        returncode=3,
        signal_method="CTRL_BREAK_EVENT",
        platform_name="win32",
    )


@pytest.mark.parametrize("returncode", [0, 42, 3221225477, -9])
def test_graceful_exit_code_rejects_unexpected_windows_codes(
    common: ModuleType,
    server: ModuleType,
    returncode: int,
) -> None:
    with pytest.raises(common.ReleaseVerificationError, match="Unexpected") as caught:
        server._validate_graceful_exit_code(
            returncode=returncode,
            signal_method="CTRL_BREAK_EVENT",
            platform_name="win32",
        )

    assert caught.value.process_returncode == returncode


def test_graceful_exit_code_uses_narrow_non_windows_policy(
    common: ModuleType,
    server: ModuleType,
) -> None:
    server._validate_graceful_exit_code(
        returncode=0,
        signal_method="SIGINT",
        platform_name="linux",
    )
    with pytest.raises(common.ReleaseVerificationError, match="Unexpected"):
        server._validate_graceful_exit_code(
            returncode=-2,
            signal_method="SIGINT",
            platform_name="linux",
        )


def test_project_identity_has_no_release_tool_version_source(build: ModuleType) -> None:
    assert build._project_identity({"project": {"name": "sample-product", "version": "7.8.9"}}) == (
        "sample-product",
        "7.8.9",
    )
    assert not hasattr(build, "_PACKAGE_VERSION")


def test_final_source_integrity_rejects_changed_head(build: ModuleType, common: ModuleType) -> None:
    build._require_stable_source_sha(initial_sha="a" * 40, final_sha="a" * 40)

    with pytest.raises(common.ReleaseVerificationError, match="HEAD changed"):
        build._require_stable_source_sha(initial_sha="a" * 40, final_sha="b" * 40)


def test_manifest_covers_every_recipient_file_without_self_hash(
    kit: ModuleType,
) -> None:
    wheel = "sample_product-7.8.9-py3-none-any.whl"
    covered_names = kit._expected_kit_names(wheel) - {kit._MANIFEST_NAME}
    file_hashes = {name: hashlib.sha256(name.encode()).hexdigest() for name in covered_names}

    manifest = kit._build_manifest(
        product_name="sample-product",
        package_version="7.8.9",
        source_head_sha="a" * 40,
        source_tree_clean_at_build_start=False,
        certification_mode="development",
        python_version="3.12.10",
        uv_version="uv 0.8.22",
        build_backend="hatchling.build",
        build_requirements=["hatchling==1.32.3"],
        wheel_filename=wheel,
        file_hashes=file_hashes,
        ffmpeg_version="ffmpeg version test",
        ffprobe_version="ffprobe version test",
    )

    assert manifest["source"] == {
        "head_sha_at_build_start": "a" * 40,
        "tree_clean_at_build_start": False,
    }
    assert manifest["product_name"] == "sample-product"
    assert manifest["package_version"] == "7.8.9"
    assert manifest["certification_mode"] == "development"
    assert manifest["candidate_nature"] == "non-certifying development candidate"
    assert "uncommitted changes may be present" in manifest["artifact_set_claim"]
    assert "tree_clean_at_certification" not in manifest["source"]
    assert manifest["manifest_self_hash"] is None
    assert "LICENSE" in covered_names
    assert {item["path"] for item in manifest["covered_files"]} == covered_names
    assert {item["path"] for item in manifest["required_companion_files"]} == (
        covered_names - {wheel}
    )
    assert all(not Path(item["path"]).is_absolute() for item in manifest["covered_files"])


def test_kit_inventory_rejects_missing_and_excluded_content(
    common: ModuleType, kit: ModuleType
) -> None:
    wheel = "sample_product-7.8.9-py3-none-any.whl"
    expected = kit._expected_kit_names(wheel)
    assert expected == {
        wheel,
        "runtime-constraints.txt",
        "LICENSE",
        "config.example.yaml",
        ".env.example",
        "generate_release_demo_media.py",
        "MVP_HANDOFF.md",
        "CHANGELOG.md",
        "release-manifest.json",
    }

    kit._validate_kit_inventory(set(expected), expected)
    with pytest.raises(common.ReleaseVerificationError, match="inventory"):
        kit._validate_kit_inventory(expected | {"runtime/results/result.json"}, expected)
    with pytest.raises(common.ReleaseVerificationError, match="inventory"):
        kit._validate_kit_inventory(expected - {"MVP_HANDOFF.md"}, expected)
    with pytest.raises(common.ReleaseVerificationError, match="inventory"):
        kit._validate_kit_inventory(expected - {"LICENSE"}, expected)


@pytest.mark.parametrize(
    "unsafe_name",
    [
        "../escape.txt",
        "/absolute.txt",
        "C:/absolute.txt",
        "nested/../escape.txt",
        "nested\\escape.txt",
    ],
)
def test_zip_member_validation_rejects_traversal_and_absolute_paths(
    common: ModuleType,
    kit: ModuleType,
    unsafe_name: str,
) -> None:
    expected = {"release-manifest.json"}

    with pytest.raises(common.ReleaseVerificationError, match="Unsafe ZIP member"):
        kit._validate_zip_member_names([unsafe_name], expected)


def test_zip_member_validation_rejects_duplicates(common: ModuleType, kit: ModuleType) -> None:
    with pytest.raises(common.ReleaseVerificationError, match="duplicate"):
        kit._validate_zip_member_names(
            ["release-manifest.json", "release-manifest.json"],
            {"release-manifest.json"},
        )


def test_failure_redaction_removes_raw_and_derived_auth_material(
    common: ModuleType,
) -> None:
    credentials, basic_header, bearer_header, secret_values = (
        common._auth_headers_and_redaction_values(
            api_token="api-secret",
            webui_username="gate-user",
            webui_password="web-secret",
        )
    )
    basic_payload = basic_header.removeprefix("Basic ")
    message = " ".join(
        (
            "api-secret",
            "gate-user",
            "web-secret",
            credentials,
            basic_payload,
            basic_header,
            bearer_header,
            f"Authorization: {basic_header}",
            f"Authorization: {bearer_header}",
        )
    )

    redacted = common._redact(message, secret_values)

    for secret in secret_values:
        assert secret not in redacted
    assert "<redacted>" in redacted


def test_result_validation_uses_explicit_expected_application_version(
    common: ModuleType,
    probes: ModuleType,
) -> None:
    result = {
        "schema_version": "1.0",
        "analysis_id": "analysis-id",
        "status": "completed",
        "stage": "finished",
        "completeness": {"status": "complete"},
        "analyzers": [
            {
                "analyzer_id": "audio_pcm_quality",
                "analyzer_version": "1.0.0",
                "status": "completed",
            }
        ],
        "risk_assessment": {"final_level": "unknown"},
        "recommendation": {"text": "review"},
        "cleanup": {"status": "completed"},
        "processing": {"application_version": "7.8.9"},
    }

    evidence = probes._validate_result(
        result=result,
        analysis_id="analysis-id",
        suffix=".wav",
        expected_application_version="7.8.9",
    )

    assert evidence["status"] == "passed"
    with pytest.raises(common.ReleaseVerificationError, match="structural validation"):
        probes._validate_result(
            result=result,
            analysis_id="analysis-id",
            suffix=".wav",
            expected_application_version="9.9.9",
        )


_BASE_URL = "http://127.0.0.1:39421"
_ANALYSIS_ID = "0123456789abcdef" * 2
_STATUS_PATH = f"/analyses/{_ANALYSIS_ID}"
_RESULT_PATH = f"{_STATUS_PATH}/result"
_RESULT_HEADING = "<h1>Результат анализа</h1>"
_ID_FIELD = f"<dd><code>{_ANALYSIS_ID}</code></dd>"


@pytest.fixture
def webui_probe(probes: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> partial:
    image = tmp_path / "upload.png"
    image.write_bytes(b"mock upload")
    monkeypatch.setattr(probes, "_validate_result", Mock())
    monkeypatch.setattr(probes, "_verify_persistence_and_cleanup", Mock())
    return partial(
        probes._exercise_webui,
        base_url=_BASE_URL,
        image_path=image,
        basic_header="Basic test",
        bearer_header="Bearer test",
        config_raw={},
        expected_application_version="0.1.0",
    )


@pytest.fixture
def webui_http(probes: ModuleType, monkeypatch: pytest.MonkeyPatch) -> Mock:
    exchange = Mock()
    monkeypatch.setattr(probes.transport, "_http_exchange", exchange)
    return exchange


def _webui_responses(
    status_location: str = _STATUS_PATH,
    result_location: str = _RESULT_PATH,
    page: str = _RESULT_HEADING + _ID_FIELD,
    page_status: int = 200,
) -> list[tuple[int, dict[str, str], bytes]]:
    return [
        (401, {"www-authenticate": "Basic"}, b""),
        (200, {}, b"FakeDetector"),
        (200, {"content-type": "text/css"}, b"body {}"),
        (303, {"location": status_location}, b""),
        (303, {"location": result_location}, b""),
        (page_status, {}, page.encode()),
        (200, {}, b"{}"),
    ]


@pytest.mark.parametrize(
    ("origin", "query"),
    [
        ("", ""),
        ("", "?lang=ru"),
        (_BASE_URL, "?lang=ru&refresh=off"),
    ],
    ids=["plain", "language-query", "absolute-refresh-off"],
)
def test_webui_probe_follows_redirects_with_canonical_id(
    probes: ModuleType, webui_probe: partial, webui_http: Mock, origin: str, query: str
) -> None:
    status = _STATUS_PATH + query
    result = _RESULT_PATH + query
    webui_http.side_effect = _webui_responses(origin + status, origin + result)

    _, _, _, evidence = webui_probe()

    assert evidence["analysis_id"] == _ANALYSIS_ID
    assert [call.args[:2] for call in webui_http.call_args_list[4:]] == [
        ("GET", _BASE_URL + status),
        ("GET", _BASE_URL + result),
        ("GET", f"{_BASE_URL}/api/v1/analyses/{_ANALYSIS_ID}/result"),
    ]
    probes._validate_result.assert_called_once_with(
        result={}, analysis_id=_ANALYSIS_ID, suffix=".png", expected_application_version="0.1.0"
    )
    probes._verify_persistence_and_cleanup.assert_called_once_with(
        result={}, analysis_id=_ANALYSIS_ID, config_raw={}
    )


@pytest.mark.parametrize(
    ("phase", "location"),
    [
        ("webui_upload", "/analyses/not-an-id"),
        ("webui_upload", "/analyses/" + _ANALYSIS_ID.upper()),
        ("webui_upload", f"/elsewhere/{_ANALYSIS_ID}"),
        ("webui_upload", _RESULT_PATH),
        ("webui_upload", _STATUS_PATH + "#fragment"),
        ("webui_upload", "http://elsewhere.invalid" + _STATUS_PATH),
        ("webui_result", _STATUS_PATH),
        ("webui_result", _RESULT_PATH.replace(_ANALYSIS_ID, "b" * 32)),
        ("webui_result", "//elsewhere.invalid" + _RESULT_PATH),
    ],
)
def test_webui_probe_rejects_invalid_redirect_before_following(
    common: ModuleType, webui_probe: partial, webui_http: Mock, phase: str, location: str
) -> None:
    if phase == "webui_upload":
        webui_http.side_effect = _webui_responses(status_location=location)
        expected_requests = 4
    else:
        webui_http.side_effect = _webui_responses(result_location=location)
        expected_requests = 5

    with pytest.raises(common.ReleaseVerificationError) as caught:
        webui_probe()

    assert caught.value.phase == phase
    assert webui_http.call_count == expected_requests


@pytest.mark.parametrize(
    ("page", "page_status"),
    [
        (
            _RESULT_HEADING
            + f'<a href="{_RESULT_PATH}?lang=en">English</a>'
            + f"<dd><code>{'b' * 32}</code></dd>",
            200,
        ),
        ("<title>Результат анализа</title><h1>Ошибка</h1>" + _ID_FIELD, 200),
        (_RESULT_HEADING + _ID_FIELD, 404),
    ],
    ids=["different-displayed-id", "error-page", "http-error"],
)
def test_webui_probe_rejects_invalid_result_page(
    common: ModuleType, webui_probe: partial, webui_http: Mock, page: str, page_status: int
) -> None:
    webui_http.side_effect = _webui_responses(page=page, page_status=page_status)

    with pytest.raises(common.ReleaseVerificationError) as caught:
        webui_probe()

    assert caught.value.phase == "webui_result"
    assert webui_http.call_args.args[1] == _BASE_URL + _RESULT_PATH


def test_initial_report_is_stable_and_non_certifying(reporting: ModuleType) -> None:
    report = reporting._initial_report(output=Path("C:/gate"), development=True)

    assert report["tool_version"] == "1.0.0"
    assert report["certification_mode"] == "development"
    assert report["certified"] is False
    assert report["source_sha_at_end"] is None
    assert report["source_sha_stable"] is None
    assert report["overall_status"] == "running"


@pytest.fixture(scope="module")
def common(release_gate: ModuleType) -> ModuleType:
    return __import__("release_tooling.common", fromlist=["common"])


@pytest.fixture(scope="module")
def build(release_gate: ModuleType) -> ModuleType:
    return __import__("release_tooling.build", fromlist=["build"])


@pytest.fixture(scope="module")
def kit(release_gate: ModuleType) -> ModuleType:
    return __import__("release_tooling.kit", fromlist=["kit"])


@pytest.fixture(scope="module")
def server(release_gate: ModuleType) -> ModuleType:
    return __import__("release_tooling.server", fromlist=["server"])


@pytest.fixture(scope="module")
def probes(release_gate: ModuleType) -> ModuleType:
    return __import__("release_tooling.probes", fromlist=["probes"])


@pytest.fixture(scope="module")
def reporting(release_gate: ModuleType) -> ModuleType:
    return __import__("release_tooling.reporting", fromlist=["reporting"])
