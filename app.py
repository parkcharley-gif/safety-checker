import streamlit as st
from PIL import Image
from google import genai

# 페이지 설정
st.set_page_config(page_title="연구실/현장 안전점검 AI 분석기", layout="centered")

st.title("🛡️ 현장 안전점검 AI 분석 시스템")
st.write("현장 사진을 업로드하면 AI가 법적 기준과 안전수칙에 맞춰 분석해 드립니다.")

# API 키 입력
api_key = st.text_input("Google Gemini API Key를 입력하세요", type="password")

# 파일 업로더
uploaded_file = st.file_uploader("안전점검 대상 사진을 업로드하세요 (JPG, PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="업로드된 점검 사진", use_container_width=True)
    
    if st.button("🔍 안전 지적사항 분석 시작"):
        if not api_key:
            st.error("API 키를 먼저 입력해주세요!")
        else:
            with st.spinner("AI가 사진을 정밀 분석 중입니다..."):
                try:
                    # 최신 공식 SDK 클라이언트 생성
                    client = genai.Client(api_key=api_key)
                    
                    prompt = """
                    이 사진은 연구실 및 산업 현장의 안전점검 사진입니다. 사진을 분석하여 다음 4가지 항목으로 나누어 한국어로 상세히 답변해 주세요.
                    
                    1. 분야: [일반, 전기, 기계, 가스, 소방, 화공, 위생, 생물 중 가장 적합한 1가지 선택]
                    2. 지적사항: [사진에서 발견되는 안전 문제점이나 법적 위반 요소를 명확하게 기술]
                    3. 개선방안: [해당 문제를 해결하기 위한 구체적인 조치 및 개선 방법]
                    4. 관련근거: [관련된 국내 법령, 고시, 또는 안전기준 명시]
                    
                    결과는 보기 쉽게 마크다운 형식으로 출력해 주세요.
                    """
                    
                    # 사용 가능한 모델을 자동으로 테스트하며 찾아내는 안전 순회 로직
                    candidate_models = ['gemini-1.5-flash', 'gemini-1.5-pro', 'gemini-2.0-flash']
                    response = None
                    used_model = None
                    
                    for model_name in candidate_models:
                        try:
                            response = client.models.generate_content(
                                model=model_name,
                                contents=[image, prompt]
                            )
                            used_model = model_name
                            break
                        except Exception:
                            continue
                    
                    # 만약 위 모델들 모두 안되면 시스템 목록에서 직접 탐색
                    if response is None:
                        for m in client.models.list():
                            try:
                                name = m.name.replace('models/', '')
                                response = client.models.generate_content(model=name, contents=[image, prompt])
                                used_model = name
                                break
                            except Exception:
                                continue
                                
                    if response is None:
                        raise Exception("현재 API 키로 접근 가능한 멀티모달 모델을 찾지 못했습니다.")
                    
                    st.success(f"분석이 완료되었습니다! (사용 모델: {used_model})")
                    st.markdown("---")
                    st.markdown(response.text)
                    
                except Exception as e:
                    st.error(f"분석 중 오류가 발생했습니다: {e}")