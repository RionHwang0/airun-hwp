#!/bin/bash
# 테스트 실행 스크립트

set -e

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== airun-hwp 테스트 실행 ===${NC}\n"

# 프로젝트 루트로 이동
cd "$(dirname "$0")/.."

# Python 경로 확인
if ! python -c "import airun_hwp" 2>/dev/null; then
    echo -e "${YELLOW}airun_hwp 모듈을 찾을 수 없습니다. PYTHON_PATH를 설정합니다...${NC}"
    export PYTHONPATH="$(pwd):$PYTHONPATH"
fi

# 의존성 확인
echo -e "${BLUE}의존성 확인 중...${NC}"
if ! python -c "import pytest" 2>/dev/null; then
    echo -e "${RED}pytest가 설치되지 않았습니다. 설치하세요:${NC}"
    echo "pip install -e .[dev]"
    exit 1
fi

# 테스트 옵션
COVERAGE="--cov=airun_hwp --cov-report=term-missing --cov-report=html"
PARALLEL="-n auto"  # 병렬 실행
MARKERS=""  # 마커 필터

# 인자 파싱
while [[ $# -gt 0 ]]; do
    case $1 in
        --no-coverage)
            COVERAGE=""
            shift
            ;;
        --no-parallel)
            PARALLEL=""
            shift
            ;;
        --unit)
            MARKERS="-m unit"
            shift
            ;;
        --integration)
            MARKERS="-m integration"
            shift
            ;;
        --reader)
            MARKERS="-m reader"
            shift
            ;;
        --writer)
            MARKERS="-m writer"
            shift
            ;;
        --models)
            MARKERS="-m models"
            shift
            ;;
        --slow)
            MARKERS="-m slow"
            shift
            ;;
        -k|--keyword)
            MARKERS="-k $2"
            shift 2
            ;;
        -v|--verbose)
            VERBOSE="-v"
            shift
            ;;
        -h|--help)
            echo "사용법: $0 [옵션]"
            echo ""
            echo "옵션:"
            echo "  --no-coverage    커버리지를 사용하지 않음"
            echo "  --no-parallel    병렬 실행을 사용하지 않음"
            echo "  --unit           단위 테스트만 실행"
            echo "  --integration    통합 테스트만 실행"
            echo "  --reader         Reader 테스트만 실행"
            echo "  --writer         Writer 테스트만 실행"
            echo "  --models         모델 테스트만 실행"
            echo "  --slow           느린 테스트 포함"
            echo "  -k <keyword>     키워드로 테스트 필터링"
            echo "  -v               상세 출력"
            echo "  -h, --help       도움말"
            exit 0
            ;;
        *)
            echo "알 수 없는 옵션: $1"
            echo "$0 --help 를 참조하세요"
            exit 1
            ;;
    esac
done

# pytest-xdist가 있는지 확인
if [[ -n "$PARALLEL" ]] && ! python -c "import xdist" 2>/dev/null; then
    echo -e "${YELLOW}pytest-xdist가 설치되지 않아 병렬 실행을 사용하지 않습니다.${NC}"
    PARALLEL=""
fi

# 테스트 실행 명령어 구성
CMD="pytest test/ $VERBOSE $MARKERS $COVERAGE $PARALLEL"

echo -e "${BLUE}테스트 실행:${NC} $CMD\n"

# 테스트 실행
if eval $CMD; then
    echo -e "\n${GREEN}✅ 모든 테스트가 성공했습니다!${NC}"

    # 커버리지 보고서
    if [[ -n "$COVERAGE" ]]; then
        echo -e "\n${BLUE}커버리지 보고서:${NC}"
        if [[ -f "htmlcov/index.html" ]]; then
            echo -e "HTML 보고서: ${YELLOW}file://$(pwd)/htmlcov/index.html${NC}"
        fi

        # 커버리지 퍼센트 추출
        COVERAGE_PERCENT=$(python -c "
import re
with open('.coverage', 'rb') as f:
    content = f.read()
    # 실제로는 coverage report를 파싱해야 함
    print('N/A')
" 2>/dev/null || echo "N/A")

        echo -e "커버리지: ${YELLOW}${COVERAGE_PERCENT}%${NC}"
    fi
else
    echo -e "\n${RED}❌ 테스트가 실패했습니다.${NC}"
    exit 1
fi