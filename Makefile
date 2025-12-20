# airun-hwp Makefile

.PHONY: help install install-dev test test-all test-unit test-integration test-reader test-writer test-models test-real clean lint format

# 기본 목표
help:
	@echo "airun-hwp 개발 도구"
	@echo ""
	@echo "사용 가능한 명령어:"
	@echo "  install      - 패키지 설치"
	@echo "  install-dev  - 개발 의존성 설치"
	@echo "  test         - 모든 테스트 실행 (단위 테스트 + 기본 통합 테스트)"
	@echo "  test-all     - 전체 테스트 실행 (느린 테스트 포함)"
	@echo "  test-unit    - 단위 테스트만 실행"
	@echo "  test-integration - 통합 테스트만 실행"
	@echo "  test-reader  - Reader 테스트만 실행"
	@echo "  test-writer  - Writer 테스트만 실행"
	@echo "  test-models  - 모델 테스트만 실행"
	@echo "  test-real    - 실제 문서 테스트만 실행"
	@echo "  clean        - 테스트 산출물 정리"
	@echo "  lint         - 코드 스타일 검사"
	@echo "  format       - 코드 포매�팅"
	@echo "  coverage     - 커버리지 보고서 생성"

# 설치
install:
	pip install -e .

install-dev:
	pip install -e .[dev]

# 테스트
test:
	python -m pytest test/test_basic.py test/test_models.py test/test_reader.py test/test_writer.py -v --no-cov

test-all:
	python -m pytest test/ -v --no-cov

test-unit:
	python -m pytest test/test_basic.py test/test_models.py -v --no-cov

test-integration:
	python -m pytest test/test_integration.py -v --no-cov

test-reader:
	python -m pytest test/test_reader.py -v --no-cov

test-writer:
	python -m pytest test/test_writer.py -v --no-cov

test-models:
	python -m pytest test/test_models.py -v --no-cov

test-real:
	python -m pytest test/test_real_documents.py -v -s --no-cov

# 테스트 스크립트
test-verbose:
	./scripts/test.sh --verbose

test-coverage:
	./scripts/test.sh

# 정리
clean:
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf coverage.xml
	rm -rf .mypy_cache

# 코드 스타일
lint:
	ruff check .
	ruff format --check .

format:
	ruff format .

# 타입 검사
type-check:
	mypy airun_hwp/

# 커버리지
coverage:
	python -m pytest test/ --cov=airun_hwp --cov-report=html --cov-report=term-missing
	@echo "HTML 보고서: htmlcov/index.html"

# 개발 서버
example:
	python examples/basic_usage.py

extract-images:
	python examples/extract_images.py

# 패키징
build:
	python -m build

# 업로드 (PyPI)
upload:
	python -m twine upload dist/*

# 업로드 (테스트 PyPI)
upload-test:
	python -m twine upload --repository testpypi dist/*