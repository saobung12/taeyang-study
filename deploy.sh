#!/usr/bin/env bash
# 태양이 학습앱 배포: main 에 커밋을 올리고, 게시용 gh-pages 브랜치를 main 과 똑같이 맞춘다.
#   사용법) bash deploy.sh "커밋 메시지"
# GitHub Pages 설정: Source = gh-pages / (root)  (이 저장소는 이렇게 설정되어 있음)
set -eu
cd "$(dirname "$0")"
REPO="saobung12/taeyang-study"
URL="https://saobung12.github.io/taeyang-study/"
MSG="${1:-태양이 학습앱 업데이트}"

git add -A
if ! git diff --cached --quiet; then
  git -c user.name="saobung12" -c user.email="saobung12@users.noreply.github.com" commit -q -m "$MSG"
fi

git push origin main
# 게시 브랜치를 main 과 동일하게 유지 (Pages 가 gh-pages 를 바라보고 있음)
git push -f origin main:gh-pages

for i in $(seq 1 30); do
  code=$(curl -s -o /dev/null -w "%{http_code}" "$URL")
  echo "확인 $i: HTTP $code"
  [ "$code" = "200" ] && break
  sleep 10
done
echo "주소: $URL"
