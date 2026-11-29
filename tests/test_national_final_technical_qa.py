import re
from pathlib import Path

import pytest


QA_PATH = Path(__file__).resolve().parents[1] / "docs/defense/A_技术问答输入.md"
QUESTIONS = (
    "AI结果为负，为什么方案仍然使用AI？",
    "这与普通优先级调度有什么区别？",
    "健康预测与6G通信调度的关系在哪里？",
    "数据是否真实、模型能否泛化、是否已经在轨部署？",
    "为什么不用Hybrid，为什么现在不重训？",
    "Learned为什么全部选择idle，为什么没有触发fallback？",
)


@pytest.fixture(scope="module")
def qa_sections():
    assert QA_PATH.is_file(), f"Missing technical Q&A: {QA_PATH}"
    qa = QA_PATH.read_text(encoding="utf-8")
    return re.split(r"^## ", qa, flags=re.MULTILINE)


def test_national_final_qa_follows_the_frozen_defense_contract(qa_sections):
    preamble, fact_card, *question_sections, checklist = qa_sections
    assert "成员 A" in preamble and "成员 C" in preamble and "最终口播稿" in preamble

    assert fact_card.startswith("事实卡\n")
    assert checklist.startswith("答辩红线清单\n\n- [ ] ")
    assert len(question_sections) == len(QUESTIONS)
    for fact in (
        "180 个登记输入",
        "540/540 次策略运行",
        "EDF 46.54%",
        "Value 51.15%",
        "Learned 0%",
        "Learned−EDF：负",
        "Learned−Value：负",
        "2160/2160",
        "fallback 0 次",
    ):
        assert fact in fact_card, fact

    answer_text = [fact_card]
    for number, (question, section) in enumerate(zip(QUESTIONS, question_sections), start=1):
        heading, *fields = re.split(r"^### ", section, flags=re.MULTILINE)
        assert heading.strip() == f"{number}. {question}"
        field_names = [field.splitlines()[0] for field in fields]
        assert field_names == ["20 秒回答", "60 秒展开", "证据与 Claim", "禁用表述"], question
        short_answer, long_answer, evidence, forbidden = [
            field.partition("\n")[2].strip() for field in fields
        ]
        assert 0 < len(short_answer) < len(long_answer), question
        assert re.search(r"\bclaim-(?:X[123]|A1|R[12])\b", evidence), question
        assert forbidden, question
        answer_text.append(f"{short_answer}\n{long_answer}")

    first_answer = answer_text[1]
    assert "上线优胜策略" in first_answer and "冻结候选" in first_answer and "未通过准入" in first_answer
    health_answer = answer_text[3]
    assert all(term in health_answer for term in ("状态输入", "任务价值", "能量预算"))
    assert "登记合成仿真" in answer_text[4]
    assert "另行登记" in answer_text[5]

    idle_answer = answer_text[6]
    assert re.search(r"加载失败[^。\n]*推理失败[^。\n]*`fallback`", idle_answer)
    assert "模型准入失败" in idle_answer

    affirmative_text = re.sub(r"[\s`]+", "", "\n".join(answer_text)).casefold()
    for claim in ("AI优于EDF", "真实卫星数据", "已经在轨部署", "已证明泛化"):
        assert claim.casefold() not in affirmative_text, claim


@pytest.mark.parametrize(
    ("question_number", "short_boundary", "expanded_boundary"),
    [
        (3, "正式任务权重按登记输入固定。", "健康状态和任务权重是独立输入。"),
        (5, "冻结发布未批准启用 Hybrid、重训或替换模型。", "本次冻结发布没有批准 Hybrid、重训或模型替换。"),
        (6, "`idle` 是合法动作，不触发回退。", "合法的 `idle` 本身不会触发 `fallback`。"),
    ],
    ids=["fixed-task-weights", "release-authorization", "idle-without-fallback"],
)
def test_both_answer_lengths_preserve_the_frozen_boundary(
    qa_sections, question_number, short_boundary, expanded_boundary
):
    _, _, *questions, _ = qa_sections
    _, short_answer, expanded_answer, *_ = re.split(
        r"^### ", questions[question_number - 1], flags=re.MULTILINE
    )
    assert short_boundary in short_answer
    assert expanded_boundary in expanded_answer
