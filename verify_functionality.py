#!/usr/bin/env python3
"""
기능 검증 스크립트
"""

import sys
import re
import base64
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from airun_hwp.reader.hwpx_reader_ordered import HWPXReaderOrdered

# Import markdown library
import markdown


def verify_basic_functionality():
    """기본 기능 검증"""
    print("=== HWPX 파서 기능 검증 ===\n")

    # 1. 기본 HWPX 파싱
    print("1. HWPX 문서 파싱 테스트")
    hwpx_path = Path(__file__).parent / "examples" / "test.hwpx"

    if not hwpx_path.exists():
        print(f"❌ 테스트 파일 없음: {hwpx_path}")
        return

    reader = HWPXReaderOrdered()
    document = reader.parse(str(hwpx_path))

    print(f"✅ HWPX 파싱 성공")
    print(f"   - 섹션 수: {len(document.sections)}")

    # 2. 텍스트 추출
    all_text = document.get_all_text()
    print(f"\n2. 텍스트 추출")
    print(f"   - 전체 텍스트 길이: {len(all_text):,}자")
    print(f"   - 처음 100자: {all_text[:100]}...")

    # 3. 이미지 추출
    print(f"\n3. 이미지 추출")
    images_dir = Path(__file__).parent / "verify_images"
    images_dir.mkdir(exist_ok=True)
    extracted_images = document.extract_images(str(images_dir))
    print(f"   - 추출된 이미지: {len(extracted_images)}개")

    # 추출된 이미지 목록
    if extracted_images:
        print("   - 이미지 목록:")
        for img in extracted_images[:5]:
            print(f"     * {img}")
        if len(extracted_images) > 5:
            print(f"     * ... 외 {len(extracted_images)-5}개")

    # 4. Markdown 변환
    print(f"\n4. Markdown 변환")
    markdown_content = document.to_markdown_ordered(
        include_metadata=True,
        images_dir=str(images_dir)
    )

    print(f"   - Markdown 길이: {len(markdown_content):,}자")

    # 이미지 참조 확인
    img_refs = re.findall(r'!\[([^\]]*)\]', markdown_content)
    print(f"   - 이미지 참조 수: {len(img_refs)}개")

    # 5. PDF 변환 (간단히)
    print(f"\n5. PDF 변환 테스트")

    # Markdown을 HTML로 변환
    md_converter = markdown.Markdown(extensions=['tables', 'fenced_code'])
    html_content = md_converter.convert(markdown_content)

    # 이미지를 Base64로 변환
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

    html_with_images = embed_images(html_content, images_dir)

    # HTML 문서 생성
    css = """
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 2cm;
            line-height: 1.6;
        }
        img { max-width: 100%; height: auto; display: block; margin: 1em auto; }
        table { border-collapse: collapse; width: 100%; margin: 1em 0; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f5f5f5; }
    </style>
    """

    full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Verification Document</title>
    {css}
</head>
<body>
    {html_with_images}
</body>
</html>"""

    # PDF 생성
    try:
        import weasyprint
        pdf_path = Path(__file__).parent / "verification.pdf"
        weasyprint.HTML(string=full_html).write_pdf(str(pdf_path))

        if pdf_path.exists():
            size = pdf_path.stat().st_size
            print(f"✅ PDF 생성 성공")
            print(f"   - 파일: {pdf_path}")
            print(f"   - 크기: {size:,} 바이트 ({size/1024:.1f} KB)")
        else:
            print("❌ PDF 생성 실패")
    except Exception as e:
        print(f"   - WeasyPrint 오류 (PDF 변환 건너뜁): {e}")
        print("   - WeasyPrint 설치 필요: pip install weasyprint")

    # 6. 요약
    print(f"\n=== 요약 ===")
    print(f"• HWPX 파싱: ✅")
    print(f"• 섹션 수: {len(document.sections)}개")
    print(f"• 텍스트 추출: ✅")
    print(f"• 이미지 추출: {len(extracted_images)}개")
    print(f"• Markdown 변환: ✅ ({len(markdown_content):,}자)")
    print(f"• 이미지 참조: {len(img_refs)}개")
    print(f"• 테이블 포함: {markdown_content.count('|') > 100}개 (예상)")


if __name__ == "__main__":
    verify_basic_functionality()