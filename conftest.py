"""
pytest configuration and fixtures
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path
from typing import Dict, Any, List
import pytest
import zipfile


# 테스트를 위해 프로젝트 루트를 파이썬 경로에 추가
sys.path.insert(0, str(Path(__file__).parent))


@pytest.fixture
def temp_dir():
    """임시 디렉토리 fixture"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_hwpx_file(temp_dir):
    """샘플 HWPX 파일 fixture"""
    hwpx_path = temp_dir / "sample.hwpx"

    # 최소한의 HWPX 파일 구조 생성
    with zipfile.ZipFile(hwpx_path, 'w') as zf:
        # mimetype
        zf.writestr("mimetype", "application/x-hwp+xml")

        # 기본 XML 파일들
        header_xml = """<?xml version="1.0" encoding="UTF-8"?>
<hwpml xmlns:hh="http://www.hancom.co.kr/hwpml/2011/head">
    <hh:DocInfo>
        <hc:summary xmlns:hc="http://www.hancom.co.kr/hwpml/2011/core">
            <hc:title>테스트 문서</hc:title>
            <hc:author>테스트 작성자</hc:author>
            <hc:subject>테스트 주제</hc:subject>
        </hc:summary>
    </hh:DocInfo>
</hwpml>"""
        zf.writestr("Contents/header.xml", header_xml)

        section_xml = """<?xml version="1.0" encoding="UTF-8"?>
<sec xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph">
    <hp:p>
        <hp:run>
            <hp:t>테스트 문단입니다.</hp:t>
        </hp:run>
    </hp:p>
</sec>"""
        zf.writestr("Contents/section0.xml", section_xml)

        # content.hpf (필수 파일)
        zf.writestr("Contents/content.hpf", "")

        # 더미 이미지 파일
        zf.writestr("BinData/test.png", b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\tpHYs\x00\x00\x0b\x13\x00\x00\x0b\x13\x01\x00\x9a\x9c\x18\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xdb\x00\x00\x00\x00IEND\xaeB`\x82")

    return hwpx_path


@pytest.fixture
def sample_hwpx_with_images(temp_dir):
    """이미지가 포함된 샘플 HWPX 파일 fixture"""
    hwpx_path = temp_dir / "sample_with_images.hwpx"

    with zipfile.ZipFile(hwpx_path, 'w') as zf:
        # mimetype
        zf.writestr("mimetype", "application/x-hwp+xml")

        # header.xml
        header_xml = """<?xml version="1.0" encoding="UTF-8"?>
<hwpml xmlns:hh="http://www.hancom.co.kr/hwpml/2011/head">
    <hh:DocInfo>
        <hc:summary xmlns:hc="http://www.hancom.co.kr/hwpml/2011/core">
            <hc:title>이미지 테스트 문서</hc:title>
        </hc:summary>
    </hh:DocInfo>
</hwpml>"""
        zf.writestr("Contents/header.xml", header_xml)

        # section0.xml (이미지 포함)
        section_xml = """<?xml version="1.0" encoding="UTF-8"?>
<sec xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph">
    <hp:p>
        <hp:run>
            <hp:t>이미지가 포함된 문서입니다.</hp:t>
        </hp:run>
    </hp:p>
    <hp:img name="test.png">
        <hp:rect width="100" height="100" />
        <hp:pos x="100" y="100" />
    </hp:img>
</sec>"""
        zf.writestr("Contents/section0.xml", section_xml)

        # content.hpf
        zf.writestr("Contents/content.hpf", "")

        # 이미지 파일
        zf.writestr("BinData/test.png", b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\tpHYs\x00\x00\x0b\x13\x00\x00\x0b\x13\x01\x00\x9a\x9c\x18\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xdb\x00\x00\x00\x00IEND\xaeB`\x82")

    return hwpx_path


@pytest.fixture
def sample_hwpx_with_tables(temp_dir):
    """표가 포함된 샘플 HWPX 파일 fixture"""
    hwpx_path = temp_dir / "sample_with_tables.hwpx"

    with zipfile.ZipFile(hwpx_path, 'w') as zf:
        # mimetype
        zf.writestr("mimetype", "application/x-hwp+xml")

        # header.xml
        header_xml = """<?xml version="1.0" encoding="UTF-8"?>
<hwpml xmlns:hh="http://www.hancom.co.kr/hwpml/2011/head">
    <hh:DocInfo>
        <hc:summary xmlns:hc="http://www.hancom.co.kr/hwpml/2011/core">
            <hc:title>표 테스트 문서</hc:title>
        </hc:summary>
    </hh:DocInfo>
</hwpml>"""
        zf.writestr("Contents/header.xml", header_xml)

        # section0.xml (표 포함)
        section_xml = """<?xml version="1.0" encoding="UTF-8"?>
<sec xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph">
    <hp:p>
        <hp:run>
            <hp:t>다음은 표입니다.</hp:t>
        </hp:run>
    </hp:p>
    <hp:tbl>
        <hp:tr>
            <hp:tc>
                <hp:p><hp:t>헤더1</hp:t></hp:p>
            </hp:tc>
            <hp:tc>
                <hp:p><hp:t>헤더2</hp:t></hp:p>
            </hp:tc>
        </hp:tr>
        <hp:tr>
            <hp:tc>
                <hp:p><hp:t>데이터1</hp:t></hp:p>
            </hp:tc>
            <hp:tc>
                <hp:p><hp:t>데이터2</hp:t></hp:p>
            </hp:tc>
        </hp:tr>
    </hp:tbl>
</sec>"""
        zf.writestr("Contents/section0.xml", section_xml)

        # content.hpf
        zf.writestr("Contents/content.hpf", "")

    return hwpx_path


@pytest.fixture
def sample_markdown(temp_dir):
    """샘플 마크다운 파일 fixture"""
    md_path = temp_dir / "sample.md"
    md_content = """---
title: 마크다운 테스트
author: 테스트 작성자
---

# 제목1

이것은 **굵은** 텍스트이고 *이탤릭* 텍스트입니다.

## 표 예제

| 컬럼1 | 컬럼2 | 컬럼3 |
|-------|-------|-------|
| 데이터1 | 데이터2 | 데이터3 |
| 데이터4 | 데이터5 | 데이터6 |

## 리스트

- 아이템1
- 아이템2
  - 중첩 아이템
- 아이템3

## 코드 블록

```python
def hello():
    print("Hello, World!")
```
"""
    md_path.write_text(md_content, encoding='utf-8')
    return md_path


@pytest.fixture
def mock_pypandoc_hwpx(mocker):
    """pypandoc-hwpx 모킹 fixture"""
    mock_subprocess = mocker.patch('subprocess.run')

    def mock_run(cmd, *args, **kwargs):
        # 성공적인 실행 가정
        mock_result = mocker.MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = ""
        mock_result.stderr = ""
        return mock_result

    mock_subprocess.side_effect = mock_run
    return mock_subprocess


@pytest.fixture(scope="session")
def test_data_dir():
    """테스트 데이터 디렉토리"""
    # 실제 테스트용 HWPX 파일이 있는 디렉토리
    # 필요한 경우 여기에 실제 파일 경로 지정
    test_dir = Path.home() / "문서"
    return test_dir if test_dir.exists() else None


def pytest_configure(config):
    """pytest 설정"""
    # 커스텀 마커 등록
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )


def pytest_collection_modifyitems(config, items):
    """테스트 아이템 수정 (마커 자동 추가 등)"""
    # 테스트 파일명에 따라 자동으로 마커 추가
    for item in items:
        # 파일명 기반 마커 추가
        if "test_reader" in str(item.fspath):
            item.add_marker(pytest.mark.reader)
        elif "test_writer" in str(item.fspath):
            item.add_marker(pytest.mark.writer)
        elif "test_models" in str(item.fspath):
            item.add_marker(pytest.mark.models)

        # 통합 테스트 감지
        if "integration" in str(item.fspath) or "test_integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)

        # 단위 테스트 기본 설정
        if not any(marker.name in ["integration", "slow"] for marker in item.iter_markers()):
            item.add_marker(pytest.mark.unit)