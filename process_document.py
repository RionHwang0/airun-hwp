#!/usr/bin/env python3
"""
문서 처리 스크립트 - HWPX를 Markdown과 PDF로 변환
"""

import sys
import os
import re
import base64
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from airun_hwp.reader.hwpx_reader_ordered import HWPXReaderOrdered
import markdown


def process_hwpx_file(hwpx_path, output_dir=None):
    """
    HWPX 파일을 처리하여 Markdown과 PDF로 변환

    Args:
        hwpx_path: HWPX 파일 경로
        output_dir: 출력 디렉토리 (None이면 기본 output 사용)
    """
    hwpx_path = Path(hwpx_path)

    if not hwpx_path.exists():
        print(f"❌ 파일 없음: {hwpx_path}")
        return

    # 출력 디렉토리 설정
    if output_dir is None:
        output_dir = Path(__file__).parent / "output"
    else:
        output_dir = Path(output_dir)

    # 파일별 출력 디렉토리 생성
    doc_output_dir = output_dir / hwpx_path.stem
    doc_output_dir.mkdir(parents=True, exist_ok=True)

    print(f"=== HWPX 문서 처리 ===")
    print(f"입력 파일: {hwpx_path}")
    print(f"출력 디렉토리: {doc_output_dir}")
    print()

    # 1. HWPX 파싱
    print("1. HWPX 문서 파싱...")
    reader = HWPXReaderOrdered()
    document = reader.parse(str(hwpx_path))
    print(f"✅ 파싱 완료 (섹션 수: {len(document.sections)})")

    # 2. 이미지 추출
    print("\n2. 이미지 추출...")
    images_dir = doc_output_dir / "images"
    images_dir.mkdir(exist_ok=True)
    extracted_images = document.extract_images(str(images_dir))
    print(f"✅ 이미지 추출 완료 ({len(extracted_images)}개)")

    # 3. Markdown 변환
    print("\n3. Markdown 변환...")
    markdown_content = document.to_markdown_ordered(
        include_metadata=True,
        images_dir="images"  # 상대 경로 사용
    )

    # Markdown 파일 저장
    md_path = doc_output_dir / f"{hwpx_path.stem}.md"
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    print(f"✅ Markdown 저장 완료: {md_path}")
    print(f"   - 파일 크기: {len(markdown_content):,}자")

    # 4. PDF 변환
    print("\n4. PDF 변환...")
    try:
        # Markdown을 HTML로 변환
        md_converter = markdown.Markdown(extensions=['tables', 'fenced_code'])
        html_content = md_converter.convert(markdown_content)

        # 이미지를 Base64로 변환하여 HTML에 임베드
        def embed_images(html_text, img_dir):
            def replace_img_tag(match):
                img_tag = match.group(0)
                src_match = re.search(r'src="([^"]*)"', img_tag)
                if src_match:
                    src = src_match.group(1)
                    if not src.startswith(('http', 'data:')):
                        img_path = Path(img_dir) / src
                        if img_path.exists():
                            with open(img_path, 'rb') as f:
                                img_data = f.read()
                            ext = img_path.suffix.lower().lstrip('.')
                            mime_type = {
                                'png': 'image/png',
                                'jpg': 'image/jpeg',
                                'jpeg': 'image/jpeg',
                                'gif': 'image/gif',
                                'bmp': 'image/bmp'
                            }.get(ext, 'image/png')
                            b64_data = base64.b64encode(img_data).decode()
                            data_url = f"data:{mime_type};base64,{b64_data}"
                            return img_tag.replace(f'src="{src}"', f'src="{data_url}"')
                return img_tag

            return re.sub(r'<img[^>]*src="[^"]*"[^>]*>', replace_img_tag, html_text)

        # CSS 스타일 정의
        css = """
        <style>
            @page {
                margin: 2cm;
            }
            body {
                font-family: 'Malgun Gothic', Arial, sans-serif;
                font-size: 11pt;
                line-height: 1.6;
                margin: 0;
                padding: 0;
            }
            h1, h2, h3, h4, h5, h6 {
                font-family: 'Malgun Gothic', Arial, sans-serif;
                font-weight: bold;
                margin-top: 1.5em;
                margin-bottom: 0.8em;
            }
            h1 { font-size: 18pt; }
            h2 { font-size: 16pt; }
            h3 { font-size: 14pt; }
            p {
                margin: 0.5em 0;
                text-align: justify;
            }
            img {
                max-width: 100%;
                height: auto;
                display: block;
                margin: 1em auto;
                page-break-inside: avoid;
            }
            table {
                border-collapse: collapse;
                width: 100%;
                margin: 1em 0;
                font-size: 10pt;
            }
            th, td {
                border: 1px solid #333;
                padding: 6px 8px;
                text-align: left;
                vertical-align: top;
            }
            th {
                background-color: #f0f0f0;
                font-weight: bold;
            }
            ul, ol {
                margin: 0.5em 0;
                padding-left: 2em;
            }
            li {
                margin: 0.3em 0;
            }
            blockquote {
                margin: 1em 0;
                padding: 0.5em 1em;
                border-left: 4px solid #ccc;
                background-color: #f9f9f9;
            }
            code {
                font-family: 'Consolas', 'Courier New', monospace;
                background-color: #f0f0f0;
                padding: 2px 4px;
                border-radius: 3px;
            }
            pre {
                font-family: 'Consolas', 'Courier New', monospace;
                background-color: #f0f0f0;
                padding: 1em;
                border-radius: 5px;
                overflow-x: auto;
                white-space: pre-wrap;
                word-wrap: break-word;
            }
        </style>
        """

        # HTML에 이미지 임베드
        html_with_images = embed_images(html_content, images_dir)

        # 전체 HTML 문서 생성
        full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{hwpx_path.stem}</title>
    {css}
</head>
<body>
    {html_with_images}
</body>
</html>"""

        # PDF 생성
        import weasyprint
        pdf_path = doc_output_dir / f"{hwpx_path.stem}.pdf"
        weasyprint.HTML(string=full_html).write_pdf(str(pdf_path))

        if pdf_path.exists():
            size = pdf_path.stat().st_size
            print(f"✅ PDF 생성 완료: {pdf_path}")
            print(f"   - 파일 크기: {size:,} 바이트 ({size/1024:.1f} KB)")
        else:
            print("❌ PDF 생성 실패")

    except ImportError:
        print("❌ WeasyPrint가 설치되지 않았습니다.")
        print("   설치 명령: pip install weasyprint")
    except Exception as e:
        print(f"❌ PDF 생성 오류: {e}")

    # 5. 요약
    print(f"\n=== 처리 완료 ===")
    print(f"• 출력 디렉토리: {doc_output_dir}")
    print(f"• 추출된 이미지: {len(extracted_images)}개")
    print(f"• Markdown: {md_path.name}")
    if (doc_output_dir / f"{hwpx_path.stem}.pdf").exists():
        pdf_size = (doc_output_dir / f"{hwpx_path.stem}.pdf").stat().st_size
        print(f"• PDF: {hwpx_path.stem}.pdf ({pdf_size/1024:.1f} KB)")

    return doc_output_dir


def main():
    """명령행 인터페이스"""
    if len(sys.argv) < 2:
        print("사용법: python process_document.py <HWPX 파일 경로> [출력 디렉토리]")
        print("예시: python process_document.py examples/test.hwpx")
        print("예시: python process_document.py /path/to/document.hwpx /custom/output")
        sys.exit(1)

    hwpx_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None

    process_hwpx_file(hwpx_file, output_dir)


if __name__ == "__main__":
    main()