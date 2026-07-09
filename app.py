import streamlit as st


st.set_page_config(
    page_title="면접 연습 RAG",
    page_icon="microphone",
    layout="wide",
)


SAMPLE_TOPICS = [
    "AI와 교육의 미래",
    "교직관",
    "진로 계획",
    "과학기술 윤리",
    "학교폭력 예방",
]


def generate_question(topic, interview_type, difficulty, reference_count):
    return (
        f"{interview_type} 관점에서 '{topic}'에 대해 답변해보세요. "
        f"난이도는 {difficulty} 수준이며, 실제 면접처럼 자신의 입장과 근거, "
        "구체적인 사례를 포함해 설명하는 것이 좋습니다."
    )


def evaluate_answer(question, answer, feedback_mode):
    detail_note = (
        "답변의 구조와 사례까지 비교적 자세히 점검했습니다."
        if feedback_mode != "간단 피드백"
        else "핵심 위주로 간단히 점검했습니다."
    )

    return {
        "summary": (
            "질문의 핵심을 이해하고 답변하려는 흐름은 좋습니다. "
            "다만 구체적인 경험이나 사례가 더 들어가면 설득력이 높아집니다."
        ),
        "scores": {
            "질문 이해도": 4,
            "논리성": 3,
            "구체성": 2,
            "표현력": 4,
        },
        "strengths": [
            "질문에서 요구하는 주제를 벗어나지 않았습니다.",
            "자신의 입장을 먼저 제시하려는 방향이 좋습니다.",
        ],
        "improvements": [
            "주장 뒤에 실제 경험, 수업 상황, 사회적 사례 중 하나를 붙이면 좋습니다.",
            "마지막 문장에서 답변의 핵심을 한 번 더 정리하면 면접관이 이해하기 쉽습니다.",
        ],
        "example": (
            "저는 이 주제에서 가장 중요한 점은 균형 잡힌 활용이라고 생각합니다. "
            "기술의 장점을 활용하되, 학생 개개인의 상황과 윤리적 문제를 함께 고려해야 합니다. "
            "예를 들어 AI를 학습 보조 도구로 활용하면 맞춤형 피드백을 줄 수 있지만, "
            "교사의 판단과 학생과의 상호작용을 대체해서는 안 됩니다."
        ),
        "follow_up": "본인이 말한 입장을 실제 학교 현장에서 어떻게 실천할 수 있을까요?",
        "note": detail_note,
    }


def get_mock_references(topic, reference_count):
    references = [
        {
            "source": "sample_interview_questions.pdf",
            "page": 12,
            "text": f"{topic}와 관련된 기출 질문 스타일을 참고한 예시 자료입니다.",
        },
        {
            "source": "sample_evaluation_criteria.pdf",
            "page": 5,
            "text": "답변은 이해도, 논리성, 구체성, 표현력을 중심으로 평가합니다.",
        },
        {
            "source": "sample_background_notes.pdf",
            "page": 21,
            "text": "사회적 쟁점은 장점과 한계를 함께 다루는 답변이 좋습니다.",
        },
    ]
    return references[:reference_count]


def pick_topic(topic):
    st.session_state.topic = topic


with st.sidebar:
    st.header("연습 설정")

    interview_type = st.selectbox(
        "면접 유형",
        ["인성 면접", "전공 면접", "시사/사회 이슈", "진로/학업계획", "랜덤"],
    )
    difficulty = st.radio("난이도", ["쉬움", "보통", "어려움"], horizontal=True)
    question_count = st.selectbox("질문 개수", [1, 3, 5])
    reference_count = st.slider("참고 자료 개수", min_value=1, max_value=3, value=3)
    feedback_mode = st.selectbox(
        "피드백 방식",
        ["자세한 피드백", "간단 피드백", "점수 포함"],
    )

    st.divider()
    st.caption("현재는 화면 테스트용 임시 기능입니다. 추후 RAG와 AI API를 연결하면 실제 자료 기반으로 작동합니다.")


st.title("면접 연습")
st.write("주제를 입력하면 면접 질문을 만들고, 답변에 대한 피드백을 확인할 수 있습니다.")

st.subheader("추천 주제")
topic_cols = st.columns(len(SAMPLE_TOPICS))
for col, sample_topic in zip(topic_cols, SAMPLE_TOPICS):
    with col:
        st.button(sample_topic, on_click=pick_topic, args=(sample_topic,), use_container_width=True)

topic = st.text_input(
    "연습할 주제",
    placeholder="예: AI와 교육의 미래",
    key="topic",
)

generate_col, reset_col = st.columns([1, 1])
with generate_col:
    generate_clicked = st.button("질문 생성", type="primary", use_container_width=True)
with reset_col:
    reset_clicked = st.button("초기화", use_container_width=True)

if reset_clicked:
    for key in ["question", "feedback", "references", "answer"]:
        st.session_state.pop(key, None)
    st.rerun()

if generate_clicked:
    if topic.strip():
        st.session_state.question = generate_question(
            topic.strip(),
            interview_type,
            difficulty,
            reference_count,
        )
        st.session_state.references = get_mock_references(topic.strip(), reference_count)
        st.session_state.feedback = None
    else:
        st.warning("주제를 먼저 입력해주세요.")


if "question" in st.session_state:
    st.divider()

    question_area, reference_area = st.columns([2, 1])

    with question_area:
        st.subheader("면접 질문")
        st.info(st.session_state.question)

        answer = st.text_area(
            "내 답변",
            height=220,
            placeholder="질문에 대한 답변을 작성하세요.",
            key="answer",
        )

        if st.button("답변 평가", type="primary"):
            if answer.strip():
                st.session_state.feedback = evaluate_answer(
                    st.session_state.question,
                    answer.strip(),
                    feedback_mode,
                )
            else:
                st.warning("답변을 입력해주세요.")

    with reference_area:
        st.subheader("참고 자료")
        for index, item in enumerate(st.session_state.get("references", []), start=1):
            with st.expander(f"{index}. {item['source']} / {item['page']}쪽"):
                st.write(item["text"])


if st.session_state.get("feedback"):
    feedback = st.session_state.feedback

    st.divider()
    st.subheader("피드백")
    st.write(feedback["summary"])
    st.caption(feedback["note"])

    score_cols = st.columns(4)
    for col, (label, score) in zip(score_cols, feedback["scores"].items()):
        with col:
            st.metric(label, f"{score}/5")

    good_col, improve_col = st.columns(2)
    with good_col:
        st.markdown("#### 좋았던 점")
        for item in feedback["strengths"]:
            st.write(f"- {item}")

    with improve_col:
        st.markdown("#### 보완할 점")
        for item in feedback["improvements"]:
            st.write(f"- {item}")

    st.markdown("#### 개선 답변 예시")
    st.success(feedback["example"])

    st.markdown("#### 추가 꼬리질문")
    st.warning(feedback["follow_up"])
