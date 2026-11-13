"""Patch final-release facts into retained high-fidelity DOCX artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil

from docx import Document


REPORT_TEXT = (
    "后端（Python 3.12）包含协议仿真、约束解码器、教师求解器、学习评分器、运行服务与证据优先RAG研判接口；"
    "前端（React/TypeScript）包含任务配置、流程主舞台、策略评估、实验矩阵、结果追溯和资产管理等页面。"
    "冻结模型包由manifest绑定weights、normalization、training_summary和model_card，运行包进一步绑定输入、配置、代码与统计版本。"
    "系统采用单端口本机服务加浏览器访问方式部署：11月10日原离线包已在C的第二台电脑完成安装、后端调用和浏览器关键路径验收；"
    "11月13日完整交付包“星地智调_完整离线包_20261113_v2”又在当前Windows 11机器的全新目录完成独立核收。"
    "131个不可变文件、8份知识文档、77个知识片段、4个集合、带4条引用的本地证据回答及五组登记场景均通过，总耗时22.85秒。"
    "上述回执证明本地离线部署、仿真业务链和RAG降级链可复现，不外推为目标星载硬件性能或真实6G网络部署效果。"
)

EVIDENCE_TEXT = (
    "第二台Windows电脑按照“获取离线包→校验哈希→创建独立环境→安装冻结依赖→启动后端→执行接口和浏览器关键路径→记录差异”"
    "的顺序完成早期包验收。在此基础上，11月13日完整交付包又在全新目录完成核收：131个不可变文件、8份知识文档、"
    "77个知识片段、4个集合、带4条引用的本地证据回答及五组登记场景全部通过，耗时约22.85秒。"
    "该验收证明本地离线部署、仿真业务流程与RAG降级链可复现，不等同于星载部署。"
)


def replace_paragraph(paragraph, text: str) -> None:
    if paragraph.runs:
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            run.text = ""
    else:
        paragraph.add_run(text)


def patch_report(source: Path, output: Path) -> None:
    shutil.copy2(source, output)
    document = Document(output)
    matches = [p for p in document.paragraphs if "B_final_release_20261112_v1" in p.text]
    if len(matches) != 1:
        raise ValueError(f"expected one report release paragraph, found {len(matches)}")
    replace_paragraph(matches[0], REPORT_TEXT)
    document.core_properties.author = ""
    document.core_properties.last_modified_by = ""
    document.save(output)


def patch_evidence(source: Path, output: Path) -> None:
    shutil.copy2(source, output)
    document = Document(output)
    summary = [p for p in document.paragraphs if "122个不可变文件" in p.text]
    release = [p for p in document.paragraphs if "deliveries/B_final_release_20261112_v1.zip" in p.text]
    if len(summary) != 1 or len(release) != 1:
        raise ValueError(f"unexpected evidence matches: summary={len(summary)}, release={len(release)}")
    replace_paragraph(summary[0], EVIDENCE_TEXT)
    replace_paragraph(release[0], "06_复现与离线包/星地智调_完整离线包_20261113_v2.zip")
    document.core_properties.author = ""
    document.core_properties.last_modified_by = ""
    document.save(output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-source", type=Path, required=True)
    parser.add_argument("--report-output", type=Path, required=True)
    parser.add_argument("--evidence-source", type=Path, required=True)
    parser.add_argument("--evidence-output", type=Path, required=True)
    args = parser.parse_args()
    patch_report(args.report_source, args.report_output)
    patch_evidence(args.evidence_source, args.evidence_output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
