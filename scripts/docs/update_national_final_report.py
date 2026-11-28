"""Create the national-final report from the protected provincial baseline."""

from __future__ import annotations

import argparse
import shutil
from io import BytesIO
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


REPLACEMENTS: dict[str, tuple[str, str | None]] = {
    "证据可追溯：每个数字可回溯至run_id与源文件（附录C）": (
        "证据可追溯：每个数字可回溯至run_id与源文件（附录A主张—证据索引及附录B复现清单）。",
        None,
    ),
    "预登记验证覆盖18类工况、180条独立轨迹和三种策略，共完成540/540次策略运行": (
        "预登记验证覆盖18类工况、180条独立轨迹和三种策略，共完成540/540次策略运行。"
        "规则基线在含随机丢失的域外工况中保持46.54%至51.15%的加权按时交付率；"
        "冻结评分器未通过上线门禁，平台据此阻断模型上线，并保留规则接管、原始轨迹和完整证据链。"
        "这组结果同时证明调度链可运行、失效模型可识别、发布口径可追溯；正式“负”结论及适用边界在第四章完整披露。",
        None,
    ),
    "工程平台已经支持场景参数编辑、真实后端运行": (
        "工程平台已经支持场景参数编辑、真实后端运行、事件流回放、策略比较、结果导出与证据追溯。"
        "预登记验证覆盖18类工况、180条独立轨迹和三种策略，完成540/540次运行，并通过独立复算与换机验收。"
        "平台不仅比较策略指标，还将场景配置、模型版本、动作理由、协议事件和结果文件绑定为可追溯链路；"
        "当学习模型未通过上线门禁时，规则基线仍可承接业务。"
        "方案当前定位为可复现的AI+6G场景设计与工程验证平台，其结论范围限定于登记仿真环境。",
        None,
    ),
    "后端（Python 3.12）包含协议仿真": (
        "后端（Python 3.12）包含协议仿真、约束解码器、教师求解器、学习评分器、运行服务与证据优先RAG研判接口；"
        "前端（React/TypeScript）包含任务配置、流程主舞台、策略评估、实验矩阵、结果追溯和资产管理等页面。"
        "冻结模型包由manifest绑定weights、normalization、training_summary和model_card，运行包进一步绑定输入、配置、代码与统计版本。"
        "系统采用单端口本机服务加浏览器访问方式部署，已先后在两台Windows 11计算机的全新目录完成离线安装、后端调用和浏览器关键路径验收。"
        "最终交付包核收覆盖131个不可变文件、8份知识文档、77个知识片段、4个集合、带4条引用的本地证据回答及五组登记场景，总耗时22.85秒。"
        "该结果证明本地离线部署、仿真业务链和RAG降级链可复现，不代表目标星载硬件性能或真实6G网络部署效果。",
        None,
    ),
    "本方案为合成环境下的设计验证": (
        "本方案完成的是合成环境下的设计验证与上线前审查。仿真协议、能量账本与随机信道均已实现，"
        "发送能耗手算与实现一致（〔E1〕）。学习评分器采用小样本合成训练；标签审计发现，初始20条观测中"
        "任务标签全零13/20、idle并列最优19/20、唯一非idle最优1/20，低能量、无窗口和窗口前到期等困难工况覆盖0/20（〔D1〕）。"
        "恢复性数据试验没有达到训练条件，因而未达到重训门槛；团队冻结原模型，避免用未经验证的新模型替换正式基线。"
        "含随机数据丢失的域外评估进一步识别出该模型的全idle退化，平台随即阻断上线并保留规则基线、原始轨迹和完整事件证据。"
        "该过程验证了系统在模型失效时仍能发现风险、隔离风险并维持可复查运行，为后续数据重建和模型升级提供明确准入条件。",
        None,
    ),
    "截至2026年11月10日，180条输入和540次策略运行全部完成": (
        "截至2026年11月10日，180条输入和540次策略运行全部完成；运行索引记录540个started和540个completed，"
        "失败、缺失与重试均为0。分析摘要、配对差和失败台账均由冻结源码生成，"
        "独立复核端使用结果包内冻结源码重算后得到逐字节一致的核心产物。",
        None,
    ),
    "模型上线校验。": (
        "可信上线门禁与安全接管。冻结Learned在本批正式实验中的平均加权按时交付率为0%，成功载荷0 B；"
        "2160次模型决策全部选择idle，推理过程没有触发回退。Learned相对EDF的总体均值差为−46.54个百分点，"
        "95%置信区间[−49.42, −43.59]；相对Value为−51.15个百分点，95%置信区间[−53.86, −48.31]，"
        "两组正式结论均为“负”。该结果表明冻结评分器不能从小样本支持域直接迁移到随机丢失正式环境，"
        "当前版本未通过上线门禁。平台保持规则基线继续承接调度，同时保留全部失败轨迹，"
        "并通过约束层与发布校验阻止失效模型进入业务结论。",
        "可信上线门禁与安全接管。",
    ),
    "统一发布对象formal-v2-release-20261112-v1": (
        "统一发布对象formal-v2-release-20261112-v1绑定原始摘要、运行索引、冻结模型、结果包和独立复核记录，"
        "发布对象SHA256前缀为c26a9765…，完整哈希列于附录B与佐证材料。"
        "发布复核确认两组比较均为“负”，同时逐字节保留复核前的原始摘要，证明发布流程没有回写或美化原始证据。"
        "发布范围仅限本批登记合成域，不构成AI增益、真实卫星数据或真实6G网络部署效果证明。"
        "下一版模型需要以来源级划分覆盖等待严格占优、发送严格占优、ACK丢失、数据丢失、在途、重传和长时域工况，"
        "并在独立留出集上重新评估。",
        None,
    ),
    "正式实验已经量化两层价值": (
        "正式实验量化了三层价值。第一层是业务可用性：规则基线在域外随机丢失环境中仍完成46.54%至51.15%的加权按时交付，"
        "证明协议、能量账本和任务执行链可以贯通运行。第二层是可信治理：平台识别并隔离冻结Learned的全idle退化，"
        "通过版本绑定、配对统计和发布复核阻止失效模型进入业务结论。第三层是工程复现：本机CPU端到端决策时延中位约3.062 ms、"
        "P95约5.755 ms，教师求解成本7—24 ms/状态（〔E2〕）；141项前端回归、TypeScript检查、生产构建以及后端741项测试均已完成，"
        "另有1项Linux专用检查因平台不适用而跳过。上述时延仅代表当前计算机环境，不代表目标星载硬件性能。",
        None,
    ),
}

APPENDIX_A = (
    "附录A 数据字典与验证口径：Observation字段（表16）、事件流字段（表17）、"
    "生成协议参数（表18）、术语表（表19）及主张—证据索引（表20）；"
)
APPENDIX_B = "附录B 提交与复现清单：代码、数据、模型、结果、复现步骤与哈希（表21）。"


def _clear_paragraph(paragraph) -> None:
    for child in list(paragraph._p):
        if child.tag.endswith("}pPr"):
            continue
        paragraph._p.remove(child)


def _write_paragraph(paragraph, text: str, bold_lead: str | None = None) -> None:
    _clear_paragraph(paragraph)
    if bold_lead:
        lead = paragraph.add_run(bold_lead)
        lead.bold = True
        paragraph.add_run(text[len(bold_lead) :])
    else:
        paragraph.add_run(text)


def _find_one(document: Document, marker: str):
    matches = [paragraph for paragraph in document.paragraphs if marker in paragraph.text]
    if len(matches) != 1:
        raise ValueError(f"expected one paragraph containing {marker!r}, found {len(matches)}")
    return matches[0]


def _find_count(document: Document, marker: str, expected: int):
    matches = [paragraph for paragraph in document.paragraphs if marker in paragraph.text]
    if len(matches) != expected:
        raise ValueError(
            f"expected {expected} paragraphs containing {marker!r}, found {len(matches)}"
        )
    return matches


def _remove_paragraph(paragraph) -> None:
    parent = paragraph._p.getparent()
    parent.remove(paragraph._p)


def _extract_cover_logo(document: Document) -> bytes:
    header_part = document.sections[0].header.part
    images = [
        relationship.target_part.blob
        for relationship in header_part.rels.values()
        if relationship.reltype.endswith("/image")
    ]
    if len(images) != 1:
        raise ValueError(f"expected one cover-header logo, found {len(images)}")
    return images[0]


def _set_header_logo(header, logo: bytes) -> None:
    header.is_linked_to_previous = False
    paragraph = header.paragraphs[0]
    _clear_paragraph(paragraph)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.first_line_indent = None
    paragraph.add_run().add_picture(BytesIO(logo), width=Inches(1.45))


def _apply_body_header_logos(document: Document) -> None:
    if len(document.sections) < 2:
        raise ValueError("expected a cover section and a body section")
    logo = _extract_cover_logo(document)
    for section in document.sections[1:]:
        for header in (
            section.header,
            section.first_page_header,
            section.even_page_header,
        ):
            _set_header_logo(header, logo)


def patch_report(source: Path, output: Path) -> None:
    shutil.copy2(source, output)
    document = Document(output)

    if len([p for p in document.paragraphs if p.text == "日期：2026年11月13日"]) != 1:
        raise ValueError("the corrected cover date was not found exactly once")

    for marker, (replacement, bold_lead) in REPLACEMENTS.items():
        _write_paragraph(_find_one(document, marker), replacement, bold_lead)

    for paragraph in _find_count(document, "事件流字段（七类事件）", 2):
        _write_paragraph(paragraph, "事件流字段（九类事件）")
    _write_paragraph(_find_one(document, "附录A 数据字典与参数表"), APPENDIX_A)
    _write_paragraph(_find_one(document, "附录B 提交与复现清单"), APPENDIX_B)
    _remove_paragraph(_find_one(document, "附录C 主张—证据索引表"))
    _remove_paragraph(_find_one(document, "附录D 术语表"))
    _apply_body_header_logos(document)

    document.core_properties.author = ""
    document.core_properties.last_modified_by = ""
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
