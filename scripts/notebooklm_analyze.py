#!/usr/bin/env python3
"""
NotebookLM 자동 심층 분석 스크립트
URL → 목차 생성 → 항목별 심층 질의 → MD 파일 저장
"""

import subprocess
import json
import re
import sys
import os
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# ─── 저장 폴더 ──────────────────────────────────────────────────────────────
SAVE_DIR = r"G:\내 드라이브\은지\notebooklm"


# ─── 유틸 ────────────────────────────────────────────────────────────────────
def run_nlm(args):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    cmd = [sys.executable, "-m", "notebooklm"] + args
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        cwd=str(Path.home()),
    )
    return result.stdout, result.stderr, result.returncode


def extract_notebook_id(url):
    patterns = [
        r"notebook/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})",
        r"notebook/([0-9a-f-]{32,})",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    return None


def get_notebook_title(notebook_id):
    stdout, _, code = run_nlm(["list", "--json"])
    if code != 0:
        return ""
    try:
        data = json.loads(stdout)
        notebooks = data if isinstance(data, list) else data.get("notebooks", [])
        for nb in notebooks:
            nb_id = nb.get("id", "")
            if nb_id == notebook_id or nb_id.startswith(notebook_id[:8]):
                return nb.get("title", "")
    except Exception:
        pass
    return ""


def ask(question, notebook_id, conv_id=None):
    """NotebookLM에 질문하고 (answer, conv_id) 반환."""
    args = ["ask", question, "--notebook", notebook_id]
    if conv_id:
        args += ["-c", conv_id]

    stdout, stderr, code = run_nlm(args)

    if code != 0:
        print(f"    [ERROR] notebooklm ask 실패 (code={code}): {stderr[:300]}")
        return "", conv_id

    # Answer 텍스트 추출
    answer = stdout
    if "Answer:" in answer:
        answer = answer.split("Answer:", 1)[1]

    # 불필요한 후미 행 제거
    answer = re.sub(r"\nConversation:.*$", "", answer, flags=re.MULTILINE)
    answer = re.sub(r"\nShell cwd.*$", "", answer, flags=re.MULTILINE)
    answer = answer.strip()

    # 대화 ID 추출 (여러 형식 대응)
    # "Conversation: <id>" 또는 "Continuing conversation <id>..." 또는 "Resumed conversation <id>..."
    m = re.search(r"(?:Conversation:|Continuing conversation|Resumed conversation)\s+([0-9a-f-]{8,})", stdout)
    new_conv_id = m.group(1).rstrip(".") if m else conv_id

    return answer, new_conv_id


# ─── 목차 파싱 ───────────────────────────────────────────────────────────────
def _clean_title(text):
    """괄호 인용, 마크다운 기호 제거."""
    text = re.sub(r"\s*\[[\d,\s\-]+\].*$", "", text)  # [1-4], [5] 등 인용 제거
    text = re.sub(r"\s*\(.*?\)\s*$", "", text)
    return text.strip()


def parse_toc_from_text(toc_text):
    """마크다운 목차 텍스트에서 대분류/소분류 항목을 추출.

    지원하는 형식:
      A) 대분류 I. 제목  /  소분류 1. 제목        (로마 숫자)
      B) [대분류 1] 제목  /  [소분류 1-1] 제목    (대괄호 + 아라비아 숫자)
      C) 대분류 1. 제목  /  소분류 1-1. 제목      (아라비아 숫자 혼합)
      D) 대분류 1. 제목  /  1.1 소분류 제목       (번호만, 소분류 키워드 없음)
    """
    items = []
    current_major_num = ""
    current_major_title = ""

    for line in toc_text.split("\n"):
        clean = re.sub(r"[*#`_>]", "", line).strip()

        # ── 형식 B: [대분류 N] 제목
        m = re.search(r"\[대분류\s+(\d+)\]\s*(.+)", clean, re.IGNORECASE)
        if m:
            current_major_num = m.group(1).strip()
            current_major_title = _clean_title(m.group(2))
            continue

        # ── 형식 A: 대분류 I. 제목 (로마 숫자)
        m = re.search(r"대분류\s+([IVXLCDM]+)[.\s]+(.+)", clean, re.IGNORECASE)
        if m:
            current_major_num = m.group(1).strip()
            current_major_title = _clean_title(m.group(2))
            continue

        # ── 형식 C: 대분류 N. 제목 (아라비아)
        m = re.search(r"대분류\s+(\d+)[.\s]+(.+)", clean, re.IGNORECASE)
        if m:
            current_major_num = m.group(1).strip()
            current_major_title = _clean_title(m.group(2))
            continue

        # ── 형식 B: [소분류 N-M] 제목
        m = re.search(r"\[소분류\s+(\d+)-(\d+)\]\s*(.+)", clean, re.IGNORECASE)
        if m and current_major_num:
            minor_num = m.group(2).strip()
            minor_title = _clean_title(m.group(3))
            items.append({
                "대분류번호": current_major_num,
                "대분류제목": current_major_title,
                "소분류번호": minor_num,
                "소분류제목": minor_title,
            })
            continue

        # ── 형식 A/C: 소분류 N. 제목 또는 소분류 N-M. 제목
        m = re.search(r"소분류\s+\d*-?(\d+)[.\s]+(.+)", clean, re.IGNORECASE)
        if m and current_major_num:
            minor_num = m.group(1).strip()
            minor_title = _clean_title(m.group(2))
            items.append({
                "대분류번호": current_major_num,
                "대분류제목": current_major_title,
                "소분류번호": minor_num,
                "소분류제목": minor_title,
            })
            continue

        # ── 형식 D: N.M 소분류 제목 (소분류 키워드 없이 번호만, 예: "1.1 제목")
        m = re.match(r"^(\d+)\.(\d+)\s+(.+)", clean)
        if m and current_major_num:
            line_major = m.group(1)
            minor_num = m.group(2)
            minor_title = _clean_title(m.group(3))
            items.append({
                "대분류번호": line_major,
                "대분류제목": current_major_title,
                "소분류번호": minor_num,
                "소분류제목": minor_title,
            })

    return items


def parse_toc_via_nlm_json(notebook_id, conv_id):
    """NotebookLM에 JSON 목록 출력을 요청해 항목 추출 (텍스트 파싱 실패 시 폴백)."""
    question = (
        "위에서 만들어준 목차의 항목들을 아래 JSON 형식 배열로만 출력해줘. "
        "설명 없이 JSON만 출력해야 해:\n"
        '[{"대분류번호":"I","대분류제목":"...","소분류번호":"1","소분류제목":"..."}]'
    )
    answer, conv_id = ask(question, notebook_id, conv_id)

    m = re.search(r"\[.*?\]", answer, re.DOTALL)
    if m:
        try:
            return json.loads(m.group()), conv_id
        except json.JSONDecodeError:
            pass
    return None, conv_id


# ─── 로마 숫자 정렬 ──────────────────────────────────────────────────────────
def roman_to_int(s):
    if str(s).isdigit():
        return int(s)
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total, prev = 0, 0
    for ch in reversed(str(s).upper()):
        v = vals.get(ch, 0)
        total += v if v >= prev else -v
        prev = v
    return total


# ─── MD 빌더 ─────────────────────────────────────────────────────────────────
def build_md(url, notebook_title, toc_answer, answers, items):
    title = notebook_title or "NotebookLM 분석 결과"
    lines = [
        f"# {title} - 완전 해설",
        "",
        f"> **분석 날짜:** {datetime.now().strftime('%Y-%m-%d')}",
        f"> **노트북 URL:** {url}",
        "",
        "---",
        "",
        "## 목차",
        "",
        toc_answer,
        "",
        "---",
        "",
    ]

    groups = defaultdict(list)
    for item in items:
        groups[item["대분류번호"]].append(item)

    for major_num in sorted(groups.keys(), key=roman_to_int):
        group = groups[major_num]
        major_title = group[0]["대분류제목"]
        lines += [f"## 대분류 {major_num}. {major_title}", ""]

        for item in sorted(group, key=lambda x: int(x["소분류번호"])):
            key = f"{item['대분류번호']}-{item['소분류번호']}"
            answer = answers.get(key, "(답변 없음)")
            lines += [
                f"### 소분류 {item['소분류번호']}. {item['소분류제목']}",
                "",
                answer,
                "",
                "---",
                "",
            ]

    return "\n".join(lines)


# ─── 메인 ────────────────────────────────────────────────────────────────────
def main():
    if len(sys.argv) < 2:
        print("Usage: python notebooklm_analyze.py <notebooklm_url> [output_filename]")
        sys.exit(1)

    url = sys.argv[1].strip()
    custom_filename = sys.argv[2].strip() if len(sys.argv) > 2 else None

    # 1. 노트북 ID 추출
    notebook_id = extract_notebook_id(url)
    if not notebook_id:
        print(f"❌ URL에서 노트북 ID를 찾을 수 없습니다: {url}")
        sys.exit(1)
    print(f"✅ 노트북 ID: {notebook_id}")

    # 2. 노트북 제목 조회
    print("📋 노트북 제목 조회 중...")
    notebook_title = get_notebook_title(notebook_id)
    print(f"   제목: {notebook_title or '(조회 실패, ID로 대체)'}")

    # 3. 목차 생성
    print("\n[1/3] 목차 생성 중 (NotebookLM 질의)...")
    toc_q = (
        "이 노트북에 수록된 모든 소스 문서들의 내용을 처음 접하는 사람이 완전히 이해할 수 있도록, "
        "가장 체계적이고 논리적인 학습 순서로 구체적인 목차를 만들어줘. "
        "대분류와 소분류를 모두 포함해서, 각 항목에 한 줄 설명도 붙여줘."
    )
    toc_answer, conv_id = ask(toc_q, notebook_id)
    if not toc_answer:
        print("❌ 목차 생성 실패. 인증 상태 확인: python -m notebooklm login")
        sys.exit(1)
    print(f"   완료 (대화 ID: {conv_id})")

    # 4. 목차 파싱
    print("\n[2/3] 목차 항목 파싱 중...")
    items = parse_toc_from_text(toc_answer)

    if len(items) < 2:
        print("   텍스트 파싱 결과 부족 → NotebookLM에 JSON 형식 재요청...")
        items_json, conv_id = parse_toc_via_nlm_json(notebook_id, conv_id)
        if items_json:
            items = items_json

    if not items:
        print("❌ 목차 항목 파싱 실패")
        sys.exit(1)

    print(f"   총 {len(items)}개 항목")
    for item in items:
        print(f"     대분류 {item['대분류번호']}-소분류 {item['소분류번호']}: {item['소분류제목']}")

    # 5. 항목별 심층 질의
    print(f"\n[3/3] 항목별 심층 질의 ({len(items)}개)...")
    answers = {}

    for i, item in enumerate(items, 1):
        major = item["대분류번호"]
        minor = item["소분류번호"]
        major_title = item["대분류제목"]
        title = item["소분류제목"]
        print(f"   [{i:2d}/{len(items)}] 대분류 {major}-소분류 {minor}: {title}")

        question = (
            f"이 노트북에서 다루는 주제 중 "
            f"「{major_title}」 분야의 「{title}」에 대해 "
            "소스를 처음 접하는 사람도 쉽게 이해할 수 있도록 "
            "구체적인 사례와 함께 완전히 심층 서술해줘. "
            "관련된 모든 배경·원인·경과·결과·의미를 빠짐없이 설명해줘."
        )
        # 각 항목을 독립 대화로 질의 (conv_id 미전달) → 이전 답변에 오염되지 않음
        answer, _ = ask(question, notebook_id)
        answers[f"{major}-{minor}"] = answer

        if not answer:
            print(f"         ⚠️ 빈 답변")

    # 6. MD 빌드 & 저장
    print("\n💾 파일 저장 중...")
    md_content = build_md(url, notebook_title, toc_answer, answers, items)

    os.makedirs(SAVE_DIR, exist_ok=True)

    if custom_filename:
        filename = custom_filename if custom_filename.endswith(".md") else custom_filename + ".md"
    else:
        safe_title = re.sub(r'[<>:"/\\|?*\n\r]', "_", notebook_title or notebook_id[:8])
        safe_title = safe_title[:60].strip()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        filename = f"{safe_title}_{timestamp}.md"

    filepath = os.path.join(SAVE_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(md_content)

    char_count = len(md_content)
    line_count = md_content.count("\n")

    print(f"\n{'='*60}")
    print(f"✅ 분석 완료!")
    print(f"   📄 파일: {filepath}")
    print(f"   📊 {len(items)}개 항목 · {line_count:,}줄 · {char_count:,}자")
    print(f"{'='*60}")

    return filepath


if __name__ == "__main__":
    main()
