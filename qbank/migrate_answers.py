#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将已通过 v2027.4 构建生成的稳定 ID 答案汇总规整到按 14 学科划分的干净 JSON 文件中（qbank/answers_v5/），
或一键替换旧版零散的 130+ 分片文件。

用法：
  python qbank/migrate_answers.py          # 生成预览目录 qbank/answers_v5/
  python qbank/migrate_answers.py --apply  # 将旧 answers/ 备份至 answers_legacy_bak/ 并启用新版 14 科答案库
"""

import argparse
import json
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SUBJECTS_DIR = BASE_DIR / "subjects"
ANSWERS_DIR = BASE_DIR / "answers"
OUT_DIR = BASE_DIR / "answers_v5"
BAK_DIR = BASE_DIR / "answers_legacy_bak"


def main():
    parser = argparse.ArgumentParser(description="按 14 学科与稳定 ID 规整解析库")
    parser.add_argument("--apply", action="store_true", help="备份旧 answers/ 并切换为 14 科稳定 ID 答案库")
    args = parser.parse_args()

    subj_files = sorted(SUBJECTS_DIR.glob("*.json"))
    if not subj_files:
        raise FileNotFoundError("请先运行 python qbank/build_qbank.py 生成新版 subjects/*.json")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    total_group_ans = 0
    total_case_ans = 0

    for sf in subj_files:
        data = json.loads(sf.read_text(encoding="utf-8"))
        sid = data["subjectId"]
        group_answers = {}
        case_answers = {}
        for g in data.get("groups", []):
            ans = (g.get("answer") or "").strip()
            if ans:
                group_answers[g["id"]] = ans
                total_group_ans += 1
            if g.get("type") == "case":
                for q in g.get("questions", []):
                    qans = (q.get("answer") or "").strip()
                    if qans:
                        case_answers[q["id"]] = qans
                        total_case_ans += 1

        payload = {
            "subjectId": sid,
            "subjectName": data.get("name", ""),
            "groupAnswers": group_answers,
            "caseAnswers": case_answers,
        }
        out_fp = OUT_DIR / f"{sid}_answers.json"
        out_fp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[OK] 已生成 14 科稳定 ID 解析库：{OUT_DIR}")
    print(f"[OK] 汇总题组解析 {total_group_ans} 条，独立病例解析 {total_case_ans} 条")

    if args.apply:
        if BAK_DIR.exists():
            print(f"[WARN] 备份目录 {BAK_DIR} 已存在，跳过自动替换，请手动确认后替换。")
            return
        shutil.move(str(ANSWERS_DIR), str(BAK_DIR))
        shutil.move(str(OUT_DIR), str(ANSWERS_DIR))
        print(f"[OK] 已将旧 answers/ 备份至 {BAK_DIR}，并启用新版 14 科 answers/！")


if __name__ == "__main__":
    main()
