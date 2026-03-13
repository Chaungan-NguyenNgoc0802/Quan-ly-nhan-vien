import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# ===== GOOGLE SHEETS CONNECT =====
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name(
    "service_account.json", scope
)

client = gspread.authorize(creds)

sheet = client.open_by_key(
    "1NIsykCF4aqRa_cvl7NazdGt-yzsZZtmojnVPie25maE"
).sheet1


columns = [
    "STT",
    "Mã nhân viên",
    "Tên nhân viên",
    "Giới tính",
    "Phòng ban",
    "Chức vụ"
]


# ===== LOAD DATA =====
def load_data():

    data = sheet.get_all_records()

    if len(data) == 0:
        df = pd.DataFrame(columns=columns)
    else:
        df = pd.DataFrame(data)

    return df


# ===== SAVE DATA =====
def save_data(df):

    # ⭐ đổi NaN thành chuỗi rỗng
    df = df.fillna("")

    sheet.clear()

    sheet.append_row(columns)

    for row in df.values.tolist():
        row = ["" if pd.isna(x) else x for x in row]  # ⭐ tránh NaN
        sheet.append_row(row)


df = load_data()

st.title("📋 Hệ thống quản lý nhân viên")


# ===== INPUT =====
st.sidebar.header("Thông tin nhân viên")

ma_nv = st.sidebar.text_input("Mã nhân viên")
ten_nv = st.sidebar.text_input("Tên nhân viên")

gioi_tinh = st.sidebar.selectbox(
    "Giới tính",
    ["Nam","Nữ"]
)

phong_ban = st.sidebar.text_input("Phòng ban")
chuc_vu = st.sidebar.text_input("Chức vụ")


# ===== ADD =====
if st.sidebar.button("➕ Thêm"):

    if ma_nv == "":
        st.warning("Chưa nhập mã nhân viên")

    else:

        new_row = {
            "STT": len(df)+1,
            "Mã nhân viên": ma_nv,
            "Tên nhân viên": ten_nv,
            "Giới tính": gioi_tinh,
            "Phòng ban": phong_ban,
            "Chức vụ": chuc_vu
        }

        df.loc[len(df)] = new_row

        save_data(df)

        st.success("Đã thêm nhân viên")


# ===== EDIT =====
if st.sidebar.button("✏️ Sửa"):

    idx = df[df["Mã nhân viên"] == ma_nv].index

    if len(idx) == 0:
        st.error("Không tìm thấy nhân viên")

    else:

        i = idx[0]

        df.at[i,"Tên nhân viên"] = ten_nv
        df.at[i,"Giới tính"] = gioi_tinh
        df.at[i,"Phòng ban"] = phong_ban
        df.at[i,"Chức vụ"] = chuc_vu

        save_data(df)

        st.success("Đã sửa nhân viên")


# ===== DELETE =====
if st.sidebar.button("❌ Xóa"):

    idx = df[df["Mã nhân viên"] == ma_nv].index

    if len(idx) == 0:
        st.error("Không tìm thấy nhân viên")

    else:

        df = df.drop(idx[0]).reset_index(drop=True)

        df["STT"] = range(1,len(df)+1)

        save_data(df)

        st.success("Đã xóa nhân viên")


# ===== SEARCH =====
st.subheader("🔎 Tra cứu")

search_text = st.text_input("Nhập nội dung tìm")

search_type = st.selectbox(
    "Tìm theo",
    ["Tên nhân viên","Mã nhân viên"]
)

if search_text != "":

    if search_type == "Tên nhân viên":
        df = df[df["Tên nhân viên"].str.contains(search_text, case=False)]

    else:
        df = df[df["Mã nhân viên"].str.contains(search_text, case=False)]


# ===== FILTER =====
col1, col2 = st.columns(2)

with col1:
    phongban_filter = st.text_input("Lọc phòng ban")

with col2:
    chucvu_filter = st.text_input("Lọc chức vụ")

if phongban_filter != "":
    df = df[df["Phòng ban"].str.contains(phongban_filter, case=False)]

if chucvu_filter != "":
    df = df[df["Chức vụ"].str.contains(chucvu_filter, case=False)]


# ===== SORT =====
sort_option = st.selectbox(
    "Sắp xếp",
    [
        "Mặc định",
        "STT tăng",
        "STT giảm",
        "Tên A-Z",
        "Mã A-Z"
    ]
)

if sort_option == "STT tăng":
    df = df.sort_values("STT")

elif sort_option == "STT giảm":
    df = df.sort_values("STT",ascending=False)

elif sort_option == "Tên A-Z":
    df = df.sort_values("Tên nhân viên")

elif sort_option == "Mã A-Z":
    df = df.sort_values("Mã nhân viên")


# ===== TABLE =====
st.subheader("Danh sách nhân viên")

st.dataframe(df,use_container_width=True)


# ===== SYNC =====
if st.button("🔄 Đồng bộ từ Google Sheets"):

    df = load_data()

    st.success("Đã đồng bộ")