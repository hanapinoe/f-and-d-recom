import streamlit as st
import requests
import base64


def get_base64_of_bin_file(bin_file):
    with open(bin_file, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()


img_path = "E:/study/AIP_capstone/capstone/demo/background_image/635918.jpg"
img_base64 = get_base64_of_bin_file(img_path)


# Tùy chỉnh giao diện
st.markdown(
    f"""
    <style>
    body, .stApp{{
        background-image: url("data:image/jpg;base64,{img_base64}");
        background-size: cover;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    .stApp::before {{
        content: "";
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: rgba(24, 25, 32, 0.6); /* màu phủ + độ mờ, chỉnh alpha (0.0-1.0) */
        z-index: 0;
        pointer-events: none;
    }}
    .block-container {{
        max-width: 1200px;
        padding-left: 48px;
        padding-right: 48px;
    }}
    .stTextInput > div > div > input {{
        width: 1000px !important;
    }}
    .stTable {{
        width: 1000px !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# Hàm reset input và trạng thái
def reset_input():
    st.session_state.user_input = ""
    st.session_state.result_shown = False
    st.session_state.model_name = ""
    st.session_state.data = None
    st.session_state.loading = False
    # Gọi API /reset để backend cũng reset workflow
    try:
        requests.post("http://localhost:8000/reset")
    except Exception:
        pass


# Khởi tạo trạng thái phiên làm việc
for key, value in [
    ("result_shown", False),
    ("health", ""),
    ("taste", ""),
    ("context", ""),
    ("model_name", ""),
    ("data", None),
    ("loading", False),
]:
    if key not in st.session_state:
        st.session_state[key] = value

st.markdown(
    """
    <h1 style='text-align: center; font-size: 3em; font-weight: bold;'>
        Personalized Food/Drink Recommendation
    </h1>
    """,
    unsafe_allow_html=True,
)


# Lựa chọn mô hình LLM
cols = st.columns([2, 6, 2])
with cols[1]:
    st.markdown(
        "<div style='text-align:center; font-weight:500; margin-bottom:8px;'>Select LLM Model</div>",
        unsafe_allow_html=True,
    )
    model_choice = st.radio(
        "",
        ["Qwen2.5-1.5B", "GemSUra-2B", "Qwen2.5-1.5B_LoRA", "GemSUra-2B_LoRA"],
        disabled=st.session_state.loading,
        horizontal=True,
        label_visibility="collapsed",
    )


# Chọn thông tin đầu vào
## --- Health Condition Selection ---
health_options = [
    "",
    "Tiểu đường",
    "Cao huyết áp",
    "Tim mạch",
    "Cholesterol cao",
    "Béo phì",
    "Bình thường",
]
health = st.selectbox(
    "Health Condition",
    options=health_options,
    index=0,
    disabled=st.session_state.loading,
    key="health",
    help="Chọn tình trạng sức khỏe hiện tại của bạn.",
)

## --- Taste Preference Selection ---
taste_options = [
    "",
    "Mặn",
    "Ngọt",
    "Chua",
    "Cay",
    "Đắng",
]
taste = st.selectbox(
    "Taste Preference",
    options=taste_options,
    index=0,
    disabled=st.session_state.loading,
    key="taste",
    help="Chọn khẩu vị bạn muốn.",
)

## --- Context Selection ---
context_options = [
    "",
    "Buổi sáng",
    "Buổi trưa",
    "Buổi tối",
    "Ăn nhóm",
    "Ăn một mình",
    "Thời tiết lạnh",
    "Thời tiết nóng",
    "Sau khi vận động mạnh",
    "Trước hoặc sau sự kiện (xem bóng đá, phim, dạo phố)",
    "Di chuyển (tàu, xe, máy bay)",
]
context = st.selectbox(
    "Context",
    options=context_options,
    index=0,
    disabled=st.session_state.loading,
    key="context",
    help="Chọn bối cảnh sử dụng món ăn/uống.",
)


# Nút Suggest và Reset
## Chỉ enable Suggest button khi đã đủ thông tin
can_suggest = health != "" and taste != "" and context != ""

## Tạo nút suggest và reset
cols = st.columns([2, 2, 1, 1, 2, 2])  # Tạo 6 cột, cột giữa nhỏ hơn để căn giữa
with cols[2]:
    suggest_btn = st.button(
        "Suggest", disabled=not can_suggest or st.session_state.loading
    )
with cols[3]:
    reset_btn = st.button(
        "Reset",
        on_click=reset_input,
        disabled=not st.session_state.result_shown or st.session_state.loading,
    )

if suggest_btn and not st.session_state.loading:
    st.session_state.loading = True
    st.rerun()


# Xử lý khi đang loading
if st.session_state.loading:
    st.markdown(  # Căn giữa spinner
        """
        <div style="display: flex; justify-content: center; align-items: center; height: 80px;">
        """,
        unsafe_allow_html=True,
    )
    with st.spinner("Processing..."):
        # Tải lên mô hình tương ứng
        if model_choice == "Qwen2.5-1.5B":
            st.session_state.model_name = "Qwen/Qwen2.5-1.5B"
        elif model_choice == "GemSUra-2B":
            st.session_state.model_name = "ura-hcmut/GemSUra-2B"
        elif model_choice == "Qwen2.5-1.5B_LoRA":
            st.session_state.model_name = (
                "E:/study/AIP_capstone/capstone/models/qwen2-foodanddrink-merged"
            )
        elif model_choice == "GemSUra-2B_LoRA":
            st.session_state.model_name = (
                "E:/study/AIP_capstone/capstone/models/GemSUra-2B-foodanddrink-merged"
            )
        # Đóng gói user_input thành dict
        user_input_dict = {
            "health": str(health).strip(),
            "taste": str(taste).strip(),
            "context": str(context).strip(),
        }
        # Tạo payload với định dạng đúng
        payload = {
            "model_name": st.session_state.model_name,
            "user_input": user_input_dict,
        }
        st.session_state.user_input = user_input_dict  # Lưu lại để hiển thị sau này

        # Gọi API /recommend
        try:
            response = requests.post("http://localhost:8000/recommend", json=payload)
            if response.status_code == 200:
                st.session_state.data = response.json()
                st.session_state.result_shown = True
            else:
                st.error("API returned an error or could not connect.")
        except Exception as e:
            st.error(f"Error when calling API: {e}")
        st.session_state.loading = False
        st.rerun()
        pass
    st.markdown("</div>", unsafe_allow_html=True)


# Hiển thị kết quả nếu có
if st.session_state.result_shown and st.session_state.data:
    st.write(f"Model: {st.session_state.model_name}")
    st.write(
        "Request:",
        {
            "health": st.session_state.health,
            "taste": st.session_state.taste,
            "context": st.session_state.context,
        },
    )
    st.write("Food/Drink Suggestions:")

    # Làm tròn score và đổi tên cột
    import pandas as pd

    df = pd.DataFrame(st.session_state.data["suggestions"])
    if "score" in df.columns:
        df["score"] = df["score"].apply(lambda x: round(float(x), 2))
        df = df.rename(columns={"score": "Score"})
    st.table(df)
