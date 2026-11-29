"""A changed or missing payload must fail the portable offline integrity gate."""
import json
import hashlib
import pytest
from scripts.demo_acceptance import verify_integrity


def test_runtime_gate_checks_python_wheel_abi_when_host_machine_is_unavailable(monkeypatch):
    import platform
    import sysconfig
    from scripts.demo_acceptance import runtime_supported
    monkeypatch.setattr(platform,'machine',lambda:'')
    monkeypatch.setattr(sysconfig,'get_platform',lambda:'win-amd64')
    assert runtime_supported()
    monkeypatch.setattr(sysconfig,'get_platform',lambda:'win-arm64')
    assert not runtime_supported()


def test_integrity_gate_detects_corruption_missing_and_unlisted_payload(tmp_path):
    (tmp_path/'start.py').write_bytes(b'print(1)')
    (tmp_path/'SHA256SUMS.json').write_text(json.dumps({'start.py':hashlib.sha256(b'print(1)').hexdigest()}),encoding='utf-8')
    assert verify_integrity(tmp_path) == 1
    (tmp_path/'start.py').write_bytes(b'print(2)')
    with pytest.raises(ValueError, match='hash'):
        verify_integrity(tmp_path)
    (tmp_path/'start.py').unlink()
    with pytest.raises(ValueError, match='missing'):
        verify_integrity(tmp_path)
    (tmp_path/'start.py').write_bytes(b'print(1)')
    (tmp_path/'injected.py').write_bytes(b'print(3)')
    with pytest.raises(ValueError, match='unlisted'):
        verify_integrity(tmp_path)


def test_isolated_runtime_contains_learned_scorer_dependency_closure(tmp_path):
    from scripts.build_demo_bundle import ROOT, runtime_paths
    import subprocess
    import sys
    tracked = subprocess.check_output(['git','ls-files'],cwd=ROOT,text=True).splitlines()
    for name in runtime_paths(tracked):
        dest = tmp_path/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes((ROOT/name).read_bytes())
    code = "import sys; sys.path.insert(0, sys.argv[1]); from backend.api.inference import inspect_model; print(inspect_model()['model_hash'])"
    result = subprocess.run([sys.executable,'-I','-c',code,str(tmp_path)],cwd=tmp_path,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    assert 'a5226264d3a60f7d858e4d410595668b44b8dbd4c9a8bfa05191c1fd80461e4a' in result.stdout


def test_runtime_payload_contains_every_reviewed_assistant_source():
    from backend.assistant.sources import SOURCE_SPECS
    from scripts.build_demo_bundle import ROOT, runtime_paths
    import subprocess

    tracked = subprocess.check_output(['git', 'ls-files'], cwd=ROOT, text=True).splitlines()
    payload = set(runtime_paths(tracked))

    assert 'backend/assistant/service.py' in payload
    for relative, _collection in SOURCE_SPECS:
        assert relative in payload


def test_assistant_launcher_prompts_without_persisting_a_credential():
    from scripts.build_demo_bundle import assistant_launcher_text

    launcher = assistant_launcher_text()

    assert 'Read-Host' in launcher
    assert '-AsSecureString' in launcher
    assert 'ASSISTANT_API_KEY' in launcher
    assert 'deepseek-chat' in launcher
    assert 'Set-Content' not in launcher
    assert 'Out-File' not in launcher


def test_bundle_metadata_uses_portable_archive_name(tmp_path):
    from scripts.build_demo_bundle import bundle_metadata

    archive = tmp_path / 'private-user-directory' / 'release.zip'
    archive.parent.mkdir()
    archive.write_bytes(b'portable-demo')

    metadata = bundle_metadata(archive, 'a' * 40, 144)

    assert metadata['zip'] == 'release.zip'
    assert str(tmp_path) not in json.dumps(metadata)
    assert metadata['bytes'] == len(b'portable-demo')
    assert metadata['payload_files'] == 144


def test_committed_demo_metadata_has_no_builder_path():
    from pathlib import Path
    from scripts.build_demo_bundle import ROOT

    metadata_path = (
        ROOT / '晋级之路' / 'Final_Product' / '05_演示系统'
        / '星地智调_完整离线演示包_2026-11-29_v3.metadata.json'
    )
    metadata = json.loads(metadata_path.read_text(encoding='utf-8'))

    assert metadata['zip'] == Path(metadata['zip']).name
    assert ':' not in metadata['zip']
    assert '\\' not in metadata['zip']
    assert '/' not in metadata['zip']


def test_portable_acceptance_requires_indexed_and_cited_assistant():
    from scripts.demo_acceptance import verify_assistant_http

    class Response:
        def __init__(self, payload):
            self.payload = json.dumps(payload).encode('utf-8')

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self):
            return self.payload

    class Opener:
        def open(self, request, timeout=10):
            url = request.full_url if hasattr(request, 'full_url') else str(request)
            if url.endswith('/assistant/status'):
                return Response({'mode': 'local_evidence', 'provider_configured': False, 'model': None})
            if url.endswith('/assistant/knowledge'):
                return Response({'status': {'document_count': 8, 'chunk_count': 20, 'collection_count': 4}})
            if url.endswith('/assistant/chat'):
                return Response({'mode': 'local_evidence', 'citations': [{'source_path': 'docs/report/report_v3.md'}], 'degraded_reason': 'MODEL_API_NOT_CONFIGURED'})
            raise AssertionError(url)

    result = verify_assistant_http(Opener(), 'http://127.0.0.1:8030')

    assert result == {
        'mode': 'local_evidence',
        'provider_configured': False,
        'document_count': 8,
        'chunk_count': 20,
        'collection_count': 4,
        'chat_mode': 'local_evidence',
        'citation_count': 1,
    }
