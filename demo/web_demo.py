import pandas as pd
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
        background: rgba(24, 25, 32, 0.4); /* màu trắng trong suốt */
        # backdrop-filter: blur(5px); /* hiệu ứng blur */
        # -webkit-backdrop-filter: blur(10px); /* cho Safari */
        z-index: 0;
        pointer-events: none;
    }}
    .block-container {{
        max-width: 1200px;
        padding-left: 48px;
        padding-right: 48px;
    }}
    /* Căn giữa radio buttons */
    div[role="radiogroup"] {{
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 50px;
        width: 100%;
    }}
    /* Căn giữa container của radio group */
    div[role="radiogroup"] > label {{
        margin: 0 auto;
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
cols = st.columns([2, 10, 2])
with cols[1]:
    st.markdown(
        "<div style='text-align:center; font-weight:500; margin-bottom:10px;'> Select LLM Model </div>",
        unsafe_allow_html=True,
    )
    # Thêm CSS để căn giữa radio buttons
    model_choice = st.radio(
        "",
        ["Qwen2.5-1.5B", "GemSUra-2B", "Qwen2.5-1.5B_LoRA", "GemSUra-2B_LoRA"],
        disabled=st.session_state.loading,
        horizontal=True,
        label_visibility="collapsed",
    )


# Chọn thông tin đầu vào
# --- Health Condition Selection ---
health_options = [
    "",
    "Tiểu đường",
    "Cao huyết áp",
    "Tim mạch",
    "Cholesterol cao",
    "Béo phì",
    "Bình thường",
]
cols = st.columns([2, 4, 2])
with cols[1]:
    health = st.selectbox(
        "Health Condition",
        options=health_options,
        index=0,
        disabled=st.session_state.loading,
        key="health",
        help="Chọn tình trạng sức khỏe hiện tại của bạn.",
    )

# --- Taste Preference Selection ---
taste_options = [
    "",
    "Mặn",
    "Ngọt",
    "Chua",
    "Cay",
    "Đắng",
]
cols = st.columns([2, 4, 2])
with cols[1]:
    taste = st.selectbox(
        "Taste Preference",
        options=taste_options,
        index=0,
        disabled=st.session_state.loading,
        key="taste",
        help="Chọn khẩu vị của bạn.",
    )

# --- Context Selection ---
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
cols = st.columns([2, 4, 2])
with cols[1]:
    context = st.selectbox(
        "Context",
        options=context_options,
        index=0,
        disabled=st.session_state.loading,
        key="context",
        help="Chọn bối cảnh sử dụng món ăn/thức uống.",
    )


# Nút Suggest và Reset
# Chỉ enable Suggest button khi đã đủ thông tin
can_suggest = health != "" and taste != "" and context != ""

# Tạo 5 cột để căn giữa 3 nút ở giữa
cols = st.columns([2, 2, 0.5, 2, 0.5, 2, 2])
with cols[1]:
    suggest_btn = st.button(
        "Suggest", use_container_width=True, disabled=not can_suggest or st.session_state.loading
    )
with cols[3]:
    reset_btn = st.button(
        "Reset",
        use_container_width=True,
        on_click=reset_input,
        disabled=not st.session_state.result_shown or st.session_state.loading,
    )
with cols[5]:
    show_history_btn = st.button(
        "Show History",
        use_container_width=True,
        disabled=st.session_state.loading,
    )

# Thêm CSS cho nút đẹp hơn (bo góc, đậm, spacing)
st.markdown("""
    <style>
    .stButton>button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        margin-bottom: 8px !important;
        height: 3em !important;
    }
    </style>
""", unsafe_allow_html=True)

# Xử lý nút Show History
if 'history_data' not in st.session_state:
    st.session_state.history_data = None

if show_history_btn and not st.session_state.loading:
    if st.session_state.history_data:
        # Nếu đã có dữ liệu, nhấn lần nữa sẽ ẩn đi
        st.session_state.history_data = None
    else:
        # Nếu chưa có, nhấn sẽ lấy dữ liệu và hiển thị
        try:
            resp = requests.post("http://localhost:8000/history_request")
            if resp.status_code == 200:
                data = resp.json()
                st.session_state.history_data = data.get("data", [])
            else:
                st.warning("Không thể lấy lịch sử request từ server.")
        except Exception as e:
            st.warning(f"Lỗi khi lấy lịch sử request: {e}")

if suggest_btn and not st.session_state.loading:
    st.session_state.loading = True
    st.rerun()


# Xử lý khi đang loading
if st.session_state.loading:
    st.markdown(
        """
        <div style="display: flex; justify-content: center; align-items: center; margin-top: 32px; margin-bottom: 16px;">
            <span style="font-size: 1.3em; color: white;">
                <svg width="28" height="28" viewBox="0 0 38 38" xmlns="http://www.w3.org/2000/svg" stroke="#fff">
                    <g fill="none" fill-rule="evenodd">
                        <g transform="translate(1 1)" stroke-width="2">
                            <circle stroke-opacity=".3" cx="18" cy="18" r="18"/>
                            <path d="M36 18c0-9.94-8.06-18-18-18">
                                <animateTransform
                                    attributeName="transform"
                                    type="rotate"
                                    from="0 18 18"
                                    to="360 18 18"
                                    dur="1s"
                                    repeatCount="indefinite"/>
                            </path>
                        </g>
                    </g>
                </svg>
                Processing...
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    # Xử lý backend ở đây (không cần overlay/fixed nữa)
    # Tải lên mô hình tương ứng
    if model_choice == "Qwen2.5-1.5B":
        st.session_state.model_name = "Qwen/Qwen2.5-1.5B"
    elif model_choice == "GemSUra-2B":
        st.session_state.model_name = "ura-hcmut/GemSUra-2B"
    elif model_choice == "Qwen2.5-1.5B_LoRA":
        st.session_state.model_name = (
            "./models/qwen2-foodanddrink-merged"
        )
    elif model_choice == "GemSUra-2B_LoRA":
        st.session_state.model_name = (
            "./models/GemSUra-2B-foodanddrink-merged"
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

    # Gọi API /log_request để ghi log request vào DB
    payload_log = {
        "model_name": model_choice,
        "user_input": user_input_dict,
    }
    try:
        log_response = requests.post(
            "http://localhost:8000/log_request", json=payload_log
        )
        if log_response.status_code != 200:
            st.warning("Không thể ghi log request vào DB.")
    except Exception as e:
        st.warning(f"Lỗi khi ghi log request: {e}")

    # Gọi API /recommend để xử lý chức năng đề xuất
    try:
        response = requests.post(
            "http://localhost:8000/recommend", json=payload)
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


# Hiển thị kết quả nếu có
if st.session_state.result_shown and st.session_state.data:
    st.write(f"Model: {st.session_state.model_name}")
    st.write("Food/Drink Suggestions:")
    df = pd.DataFrame(st.session_state.data["suggestions"])
    if "score" in df.columns:
        df["score"] = df["score"].apply(lambda x: round(float(x), 2))
        df = df.rename(columns={"score": "Score"})
    st.table(df)

# Hiển thị lịch sử request nếu có
if st.session_state.history_data:
    st.markdown("### Request History")
    df_history = pd.DataFrame(st.session_state.history_data)
    st.dataframe(df_history)
