import streamlit as st
import pandas as pd
import datetime

# 1. 웹 화면 기본 설정하기
st.set_page_config(page_title="대학생 금융 습관 관리 앱", layout="wide")

st.title("💰 대학생 맞춤형 금융 습관 관리 플랫폼")
st.caption("S/W 프로그래밍 기말고사 구현과제 (Vibe Coding 실전 프로젝트)")

# 2. 데이터를 저장할 빈 주머니(공간) 만들기
if 'records' not in st.session_state:
    st.session_state.records = []
if 'savings_goal' not in st.session_state:
    st.session_state.savings_goal = 100000  # 기본 저축 목표액 (10만 원)

# 3. 사이드바(화면 왼쪽 메뉴) 꾸미기
with st.sidebar:
    st.header("🎯 나의 저축 목표")
    st.session_state.savings_goal = st.number_input("이번 달 목표 저축액 (원):", min_value=0, value=st.session_state.savings_goal, step=10000)
   
    st.markdown("---")
    st.header("💡 대학생을 위한 경제 팁")
    st.info("💡 **지출 분류의 중요성:** 식비와 문화생활비를 일주일 단위로 쪼개어 관리하면 충동소비를 획기적으로 줄일 수 있습니다!")
    st.success("💰 **절약 팁:** 대학생 전용 학생증 할인 혜택 및 대중교통 청년 할인 카드를 적극 활용하세요.")

# 4. 화면을 반으로 나누기 (왼쪽: 입력창 / 오른쪽: 통계 그래프)
col1, col2 = st.columns([1, 1])

# [왼쪽 화면] 입력 칸 만들기
with col1:
    st.header("📝 수입/지출 내역 입력")
   
    name = st.text_input("항목 이름 (예: 학식, 알바비, 교재 구입):", "학식")
    category = st.selectbox("분류 항목:", ["식비", "교통비", "문화생활", "쇼핑", "수입", "기타"])
    amount_raw = st.text_input("금액을 입력하세요 (숫자만 입력):", "5500")
   
    submit_btn = st.button("내역 추가하기")
   
    # [★ 15주차 핵심 해결 포인트] 사용자가 글자를 잘못 입력했을 때 잡아주는 예외 처리
    if submit_btn:
        try:
            # 사용자가 실수로 '원', '만원'을 적거나 콤마(,)를 넣었을 때 기호들을 없애주는 정제 작업
            clean_amount = amount_raw.replace("원", "").replace("만원", "0000").replace(",", "").strip()
           
            if not clean_amount:
                raise ValueError("공백 오류")
               
            amount = int(clean_amount) # 문자를 숫자로 변환시도
           
            # 정상적으로 숫자가 맞다면, 사전(dict) 구조로 한 줄의 데이터를 묶어서 저장함
            new_record = {
                "이름": name,
                "시간": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "분류": category,
                "금액": amount
            }
            st.session_state.records.append(new_record)
            st.success(f"✔️ '{name}' 내역이 성공적으로 기록되었습니다!")
           
        except ValueError:
            # [★ 교수님 함정 타파] 문자가 들어가서 에러가 나더라도 프로그램이 안 꺼지고 경고창을 띄움
            st.error("⚠️ 경고: 잘못된 형태의 값이 들어왔습니다. 문자나 공백 없이 '숫자만 다시 입력'해 주세요.")

# [오른쪽 화면] 그래프와 통계 표 보여주기
with col2:
    st.header("📊 나의 소비 패턴 & 통계")
   
    # 만약 저장된 데이터가 있다면 표와 그래프를 그리기 시작함
    if st.session_state.records:
        df = pd.DataFrame(st.session_state.records)
        st.dataframe(df, use_container_width=True) # 표로 보여주기
       
        # for문과 if문을 활용하여 수입과 지출 분류하고 합산하기
        expense_df = df[df['분류'] != '수입']
        income_df = df[df['분류'] == '수입']
       
        total_expense = expense_df['금액'].sum()
        total_income = income_df['금액'].sum()
        net_savings = total_income - total_expense
       
        # 통계 지표 카드 3개 띄우기
        m1, m2, m3 = st.columns(3)
        m1.metric("총 수입", f"{total_income:,} 원")
        m2.metric("총 지출", f"{total_expense:,} 원")
        m3.metric("현재 순저축액", f"{net_savings:,} 원")
       
        # 저축 목표액 대비 달성률을 게이지 바(Progress bar)로 시각화
        st.markdown("### 📈 저축 목표 달성률")
        if st.session_state.savings_goal > 0:
            progress_percent = min(max(net_savings / st.session_state.savings_goal, 0.0), 1.0)
            st.progress(progress_percent)
            st.write(f"목표 달성률: **{progress_percent * 100:.1f}%** (목표액: {st.session_state.savings_goal:,} 원 기준)")
       
        # 지출 항목들을 그래프(Bar chart)로 그려주기
        if not expense_df.empty:
            st.markdown("### 🍕 소비 항목별 비율")
            category_totals = expense_df.groupby('분류')['금액'].sum()
            st.bar_chart(category_totals)
    else:
        st.info("아직 입력된 수입/지출 내역이 없습니다. 왼쪽에서 데이터를 입력해 보세요.")