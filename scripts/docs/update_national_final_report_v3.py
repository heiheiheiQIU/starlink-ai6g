"""Build the national-final V3 technical report from the protected V2 candidate.

The patch is intentionally surgical: it strengthens the engineering narrative,
AI+6G alignment, requirements traceability and authoritative references without
changing the formal experiment data or overwriting the V2 baseline.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.text.paragraph import Paragraph


REPLACEMENTS = {
    "在6G星地融合网络中，低轨卫星必须在有限可见窗口": (
        "在6G星地融合网络中，低轨卫星必须在有限可见窗口和严格能源预算内完成多类遥测回传。"
        "健康异常摘要、周期状态记录和批量历史数据同时竞争链路资源，业务系统需要持续决定传输对象、"
        "链路模式与发送时机。固定优先级难以同时兼顾任务价值、完成期限和后续能量安全，本作品因此将"
        "核心问题定义为动态任务价值与稀缺星地通信资源之间的在线匹配。"
    ),
    "平台将保守电池健康估计、任务队列、预测窗口": (
        "“星地智调”将保守电池健康估计、任务队列、预测窗口、链路模式和协议状态组织为统一观测。"
        "AI学习不同task×mode候选动作的相对价值，6G/NTN状态给出窗口、传输容量、丢失、时延和执行成本，"
        "约束解码器再检查窗口可见性、数据位置、单在途、能量储备和字节配额。系统随后执行分块发送、确认、"
        "超时重传和接收端去重，并把能耗与协议事件回写到下一轮观测，形成健康感知、价值评估、通信裁决、"
        "链路执行和状态反馈的闭环。"
    ),
    "方案采用“评分与解码分离”结构": (
        "方案采用“评分与解码分离”结构：AI负责联合状态下的价值排序，确定性约束层掌握安全边界和协议执行权。"
        "工程平台已实现五类服务接口、七页操作平台、场景参数编辑、真实后端运行、事件流回放、策略比较、"
        "结果导出与证据追溯，并在第二台Windows计算机完成离线复现。配置、模型、输入、事件、结果与发布对象"
        "均由版本和哈希绑定，便于复核、回退和后续适配。"
    ),
    "预登记验证覆盖18类工况、180条独立轨迹和三种策略": (
        "预登记验证覆盖18类工况、180条独立轨迹和三种策略，共完成540/540次运行。规则基线在含随机丢失的"
        "域外工况中保持46.54%至51.15%的加权按时交付率；冻结学习评分器未通过上线门禁，系统据此阻断模型上线，"
        "由规则基线继续承接业务，并保留全部原始轨迹、决策事件和发布证据。该结果不支持AI正增益主张，但验证了"
        "调度链可运行、失效模型可识别、风险可隔离、结果可复算。方案当前定位为可复现的AI+6G场景设计与工程验证"
        "平台，结论范围限定于登记仿真环境。"
    ),
    "AI+6G双向闭环。 本方案的6G关联不止于": (
        "运行概念与AI+6G双向闭环。 星载节点产生健康状态与遥测任务，预测服务给出未来可见窗口，调度服务读取"
        "统一观测并调用AI评分器，约束解码器把候选排序转换为可执行动作，协议执行器通过星地链路完成发送、确认、"
        "超时重传与去重，地面平台呈现过程、结果与证据。本方案的6G关联不止于“使用卫星链路”：窗口、模式速率、"
        "数据/ACK丢失、传播时延和能量储备共同定义通信可行域；AI在可行域内学习跨任务、跨模式的相对价值；"
        "确定性约束层则守住协议和能源边界。健康下界改变通信资源预算，通信执行产生的新能耗与确认事件又更新"
        "下一时刻状态，由此形成可运行、可回退、可审计的双向闭环。"
    ),
    "业务流程为六步闭环：任务到达→窗口预测": (
        "业务流程为六步闭环：任务到达→窗口预测→AI评分→约束解码→发送/确认→评估与证据。系统按工程职责分为"
        "五层：物理对象层承载星载节点、星地链路与地面操作方；数据与协议层维护任务、窗口、在途状态、确认与能量账本；"
        "AI评估层输出候选价值；通信决策层完成约束解码、规则接管与协议执行；应用呈现层提供五类服务接口和七页操作平台。"
        "五类职责通过Observation、ValuedCandidate、Decision、事件流和ResultBundle连接，并在图3中归并为状态与智能、"
        "约束与执行、证据与治理三条执行域，避免前端展示、算法评分和后端执行脱节。"
    ),
    "需求追踪矩阵（表4）将痛点、KPI与实现模块建立一一对应": (
        "需求追踪矩阵（表4）将痛点、KPI、实现模块、验证方法与证据标识建立对应关系，保证“每个需求都有实现、"
        "每个指标都有度量、每项结论都有证据”。验证用于证明实现满足已定义要求，场景确认用于判断集成系统在目标"
        "运行概念下能否满足业务方预期；两者共同构成上线前审查闭环[11]。"
    ),
}

REFERENCES = [
    "[9] ITU-R. Framework and overall objectives of the future development of IMT for 2030 and beyond: Recommendation ITU-R M.2160-0[R/OL]. Geneva: International Telecommunication Union, 2023[2026-11-28]. https://www.itu.int/rec/R-REC-M.2160-0-202311-I/en.",
    "[10] 3GPP. Solutions for NR to support non-terrestrial networks (NTN): 3GPP TR 38.821 V16.2.0[R/OL]. 2023[2026-11-28]. https://portal.3gpp.org/desktopmodules/Specifications/SpecificationDetails.aspx?specificationId=3525.",
    "[11] NASA. NASA Systems Engineering Handbook Rev 2: NASA/SP-2016-6105 Rev2[R/OL]. Washington, D.C.: National Aeronautics and Space Administration, 2016[2026-11-28]. https://science.nasa.gov/wp-content/uploads/2023/04/nasa_systems_engineering_handbook_0.pdf.",
]


def _clear_paragraph(paragraph: Paragraph) -> None:
    for child in list(paragraph._p):
        if child.tag.endswith("}pPr"):
            continue
        paragraph._p.remove(child)


def _replace_one(document: Document, marker: str, replacement: str) -> None:
    matches = [paragraph for paragraph in document.paragraphs if marker in paragraph.text]
    if marker.startswith("预登记验证覆盖18类工况") and len(matches) == 2:
        paragraph = matches[0]
    elif len(matches) != 1:
        raise ValueError(f"expected one paragraph containing {marker!r}, found {len(matches)}")
    else:
        paragraph = matches[0]
    _clear_paragraph(paragraph)
    paragraph.add_run(replacement)


def _insert_paragraph_after(document: Document, element, text: str, style: str = "Body Text") -> Paragraph:
    paragraph = document.add_paragraph(text, style=style)
    element.addnext(paragraph._p)
    return paragraph


def _find_table(document: Document, first_cell_text: str):
    matches = [
        table for table in document.tables
        if table.rows and table.rows[0].cells and table.rows[0].cells[0].text == first_cell_text
    ]
    if len(matches) != 1:
        raise ValueError(f"expected one table beginning with {first_cell_text!r}, found {len(matches)}")
    return matches[0]


def _strengthen_requirement_table(document: Document) -> None:
    table = _find_table(document, "需求ID")
    evidence = {
        "REQ-1": "R3协议测试+正式实验〔X1/X2〕",
        "REQ-2": "能耗手算与账本一致性〔E1〕",
        "REQ-3": "标签审计〔D1〕+正式实验〔X1/X2〕",
        "REQ-4": "事件回放+独立复核+发布对象",
        "REQ-5": "输入哈希+共享随机性+配对统计",
        "REQ-6": "异常边界回归+规则接管+换机验收〔R1〕",
    }
    for row in table.rows[1:]:
        req_id = row.cells[0].text.strip()
        if req_id in evidence:
            row.cells[-1].text = evidence[req_id]
    _insert_paragraph_after(
        document,
        table._tbl,
        "表4同时承担需求验证矩阵的主索引功能：功能需求由测试与正式实验验证，安全和可追溯需求由异常回归、事件回放、独立复核与换机验收验证；完整证据状态在附录A主张—证据索引中统一维护。",
    )


def _insert_imt_mapping(document: Document) -> None:
    table = _find_table(document, "融合环节")
    _insert_paragraph_after(
        document,
        table._tbl,
        "IMT-2030能力对应。 本方案以空天地一体化连接为场景基础，以AI与通信融合为决策机制：窗口与模式描述覆盖和容量，ACK、重传与去重支撑可靠性，任务期限与决策时延对应时效要求，能量账本与健康下界约束可持续运行，模型门禁、确定性解码和规则接管支撑安全与韧性。该映射说明AI直接参与通信资源分配，但不替代协议、安全边界或真实网络验证[9-10]。",
    )


def _append_references(document: Document) -> None:
    marker = "[8] HARRIS C R"
    matches = [paragraph for paragraph in document.paragraphs if marker in paragraph.text]
    if len(matches) != 1:
        raise ValueError(f"expected one final reference marker, found {len(matches)}")
    cursor = matches[0]._p
    for text in REFERENCES:
        paragraph = _insert_paragraph_after(document, cursor, text, "Body Text")
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        cursor = paragraph._p

    in_references = False
    for paragraph in document.paragraphs:
        if paragraph.text.strip() == "参考文献":
            in_references = True
            continue
        if paragraph.text.strip().startswith("附录A："):
            break
        if in_references and paragraph.text.strip().startswith("["):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT


def _apply_image_alt_text(document: Document) -> None:
    paragraphs = document.paragraphs
    for index, paragraph in enumerate(paragraphs):
        doc_properties = paragraph._p.xpath(".//wp:docPr")
        if not doc_properties:
            continue
        caption = "星地智调技术方案图件"
        for candidate in paragraphs[index + 1:index + 4]:
            text = candidate.text.strip()
            if text.startswith("图 ") or text.startswith("图"):
                caption = text
                break
        for doc_property in doc_properties:
            doc_property.set("descr", caption)
            doc_property.set("title", caption)

    header_alt = "人工智能+6G青年创新创业大赛标识"
    for section in document.sections:
        for header in (section.header, section.first_page_header, section.even_page_header):
            for paragraph in header.paragraphs:
                for doc_property in paragraph._p.xpath(".//wp:docPr"):
                    doc_property.set("descr", header_alt)
                    doc_property.set("title", header_alt)


def patch_report(source: Path, output: Path) -> None:
    if source.resolve() == output.resolve():
        raise ValueError("V3 output must not overwrite the V2 source")
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, output)
    document = Document(output)

    for marker, replacement in REPLACEMENTS.items():
        _replace_one(document, marker, replacement)

    _strengthen_requirement_table(document)
    _insert_imt_mapping(document)
    _append_references(document)
    _apply_image_alt_text(document)

    document.core_properties.author = ""
    document.core_properties.last_modified_by = ""
    document.core_properties.comments = ""
    document.save(output)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    patch_report(args.input, args.output)
    print(f"output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
