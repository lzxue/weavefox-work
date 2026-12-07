#!/usr/bin/env bash
# 一键发布：自检 -> 构建 -> 提交 -> 推送。
# 推送 main 会同时更新 GitHub Pages 和 weavefox.work，属于对外发布动作，必须显式确认。
#
# 用法:
#   bash scripts/publish.sh "content: 新增积分预算文章" --yes
#   bash scripts/publish.sh              # 只预览将要执行的步骤
set -euo pipefail
cd "$(dirname "$0")/.."

MSG="${1:-content: 更新文章}"

if [ "${2:-}" != "--yes" ]; then
  echo "将执行：自检 -> 构建 -> git commit -m \"$MSG\" -> 推送 main"
  echo "推送后 GitHub Pages 与 https://weavefox.work 会同时更新（对外可见）。"
  echo "确认后加 --yes 重跑。"
  exit 2
fi

echo "== 1/4 自检 =="
python3 scripts/check_articles.py

echo "== 2/4 构建 =="
python3 build.py > /tmp/weavefox-build.log
tail -3 /tmp/weavefox-build.log

echo "== 3/4 提交 =="
git add -A
if git diff --cached --quiet; then
  echo "没有改动，跳过提交"
else
  git commit -m "$MSG"
fi

echo "== 4/4 推送 =="
if ! git push origin main; then
  echo "直连失败，改走本机代理 127.0.0.1:7897"
  git -c http.proxy=http://127.0.0.1:7897 push origin main
fi

echo "完成。部署进度：gh run list --limit 3"