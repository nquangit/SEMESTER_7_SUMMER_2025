import requests
import random
import time
from datetime import datetime
import urllib.parse
import json

# --- 1. Dictionary ANS (giữ nguyên từ bạn) ---
ANS = {
    363359030: ["16-18", "18-22", "22-24", "Trên 24"],
    1081718616: [
        "Sinh viên Đại học",
        "Học sinh THPT",
        "Nhân viên văn phòng",
        "Freelancer",
    ],
    1659903096: ["TP. HCM", "Hà Nội", "Đà Nẵng"],
    661292514: ["Nam", "Nữ"],
    489445116: ["Rồi", "Chưa", "Đang quan tâm"],
    854239014: ["Có", "Không"],
    315976398: [
        "Không có thói quen trang trí không gian sống",
        "Không gian chật, sợ để cây vướng víu",
        "Từng trồng cây rồi mà chết nên nản",
        "Không có thời gian chăm sóc",
        "Không biết chọn cây nào phù hợp",
        "Ngại đất, sợ bẩn hoặc côn trùng",
        "Lo tốn tiền cho những thứ không cần thiết",
        "Thấy cây mini không đủ “xinh” để trang trí",
    ],
    1493793080: [
        "Có, rất cần luôn",
        "Cần dịch vụ để giải quyết vấn đề này",
        "Mình chưa từng nghĩ tới",
    ],
    478284130: [
        "Hơi tò mò đó nha",
        "Chắc vướng víu á",
        "Nếu xinh xắn và không mất công chăm thì cũng được",
    ],
}

# --- 2. Dictionary PERCENT (tỉ lệ các lựa chọn) ---
# Lưu ý: thứ tự và độ dài của list tỉ lệ phải khớp với list tương ứng trong ANS.
# Tổng mỗi list nên = 1.0.
PERCENT = {
    363359030: [
        0.05,
        0.68,
        0.20,
        0.07,
    ],  # 16-18 (10%), 18-22 (20%), 22-24 (30%), Trên 24 (40%)
    1081718616: [0.63, 0.05, 0.22, 0.06],  # chia đều
    1659903096: [0.66, 0.22, 0.10],  # TP.HCM (50%), Hà Nội (30%), Đà Nẵng (20%)
    661292514: [0.34, 0.66],  # Nam (60%), Nữ (40%)
    489445116: [0.62, 0.25, 0.13],  # Rồi (50%), Chưa (30%), Đang quan tâm (20%)
    854239014: [0.62, 0.38],  # Có (70%), Không (30%)
    315976398: [
        0.22,
        0.23,
        0.19,
        0.07,
        0.07,
        0.08,
        0.12,
        0.03,
    ],  # ví dụ phân bổ cho 8 lựa chọn
    1493793080: [0.44, 0.35, 0.21],  # ví dụ
    478284130: [0.64, 0.22, 0.14],  # ví dụ
}


# --- 3. Hàm sinh timestamp ngẫu nhiên (giữ nguyên) ---
def random_timestamp_ms(
    start_str: str = "2025-05-25 00:00:00",
    end_str: str = "2025-06-06 00:00:00",
    fmt: str = "%Y-%m-%d %H:%M:%S",
) -> int:
    dt_start = datetime.strptime(start_str, fmt)
    dt_end = datetime.strptime(end_str, fmt)
    ts_start_ms = int(dt_start.timestamp() * 1000)
    ts_end_ms = int(dt_end.timestamp() * 1000)
    return random.randint(ts_start_ms, ts_end_ms)


# --- 4. Hàm chọn câu trả lời ---
def choose_answer(entry_id: int):
    """
    Trả về:
      - Nếu entry_id KHÔNG phải 315976398: trả về một string (1 đáp án).
      - Nếu entry_id == 315976398: trả về một list các string đã chọn (>=1).
    """
    options = ANS[entry_id]
    probs = PERCENT[entry_id]

    # 4.1 Câu đa chọn (checkbox) với ID = 315976398
    if entry_id == 315976398:
        chosen_list = []
        # Duyệt qua từng option, chọn nếu random < xác suất tương ứng
        for opt_text, p in zip(options, probs):
            if random.random() < p:
                chosen_list.append(opt_text)

        # Nếu sau cùng không có mục nào được chọn (empty),
        # thì để đảm bảo ít nhất 1, ta pick 1 ngẫu nhiên theo xác suất weights:
        if not chosen_list:
            # Dùng random.choices với weights = probs để pick 1
            chosen_list = [random.choices(options, weights=probs, k=1)[0]]

        return chosen_list

    # 4.2 Các câu ĐƠN chọn (radio dropdown)
    # Dùng random.choices với weights
    return random.choices(options, weights=probs, k=1)[0]


# --- 5. Hàm xây dựng partialResponse (URL-encode JSON) ---
def build_partial_response(chosen_answers: dict, fbzx: str) -> str:
    """
    chosen_answers: dict mapping entry_id -> chuỗi trả lời (string)
    fbzx: string, ví dụ "-5504690293492856000"
    Trả về: chuỗi URL-encoded của JSON payload.
    """
    items = []
    for entry_id, answer_text in chosen_answers.items():
        items.append([None, entry_id, [answer_text], 0])
    payload = [items, None, fbzx]
    # Chuyển sang JSON string (gọn gàng)
    json_str = json.dumps(payload, separators=(",", ":"))
    # URL-encode
    return urllib.parse.quote_plus(json_str)


# --- 6. Hàm gửi 1 submission lên Google Form ---
def run_one_submission(fbzx_static: str):
    # 6.1 Sinh ngẫu nhiên timestamp
    submission_ts = str(random_timestamp_ms())

    # 6.2 Chọn câu trả lời cho mỗi question (entry_id)
    chosen = {}
    for entry_id in ANS:
        chosen[entry_id] = choose_answer(entry_id)

    # 6.3 Build partialResponse
    partial = build_partial_response(chosen, fbzx_static)
    print(f"Partial: {partial}")

    # 6.4 Chuẩn bị burp0_data (hoàn chỉnh) để POST
    burp0_data = {
        "fvv": "1",
        "partialResponse": partial,
        "pageHistory": "0,1,2,5",  # giữ nguyên như bạn dùng
        "fbzx": fbzx_static,
        "submissionTimestamp": submission_ts,
    }

    # 6.5 URL (giữ nguyên của bạn)
    burp0_url = "https://docs.google.com:443/forms/d/e/1FAIpQLSd92togCI-prZoSGfixaV_Mc7_Q0FI6yorpQn5F-8R1Q1gGtA/formResponse"

    # 6.6 Cookies & headers (giữ nguyên của bạn)
    burp0_cookies = {
        "S": "spreadsheet_forms=pIY1oTEd8OdpAkfIvGQ9IEhP6eKRRiADaUn4o-J-yEo",
        "COMPASS": "spreadsheet_forms=CjIACWuJV9IYzVIBlSRPpwfmNaM-w1FsWwZeXU4bFN2E5XaIWNezYcmeUr_48g_sg08mrRCh9YjCBho0AAlriVfMi4v-Obva-W7oIhGNiK5zAchGZ-aKrdnWh_gMNHyyUf04MBg4xYx-vkyjcJYfMw==",
        "NID": "524=C27cykyL9Es9Pz3U-Kl9aAWS3ymZQqWua9ReOUdPuyBd5DccpKGKggxW1l34mAIGHD6PWqu4Df7YUfkNoDywnCQME48z0XkjfAs5a6fXvdmkquuCSxKwhQwQ3dV4trAhVH6bjTry115sUagpa0tHoAs1jfIkMxedQciRxOrgls_lL3F0IRA2q_CXSnFWAQrWHQ",
    }
    burp0_headers = {
        "Cache-Control": "max-age=0",
        "Sec-Ch-Ua": '"Not.A/Brand";v="99", "Chromium";v="136"',
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"Windows"',
        "Accept-Language": "en-US,en;q=0.9",
        "Origin": "https://docs.google.com",
        "Content-Type": "application/x-www-form-urlencoded",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "X-Client-Data": "CN/zygE=",
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-User": "?1",
        "Sec-Fetch-Dest": "document",
        "Referer": "https://docs.google.com/forms/d/e/1FAIpQLSd92togCI-prZoSGfixaV_Mc7_Q0FI6yorpQn5F-8R1Q1gGtA/formResponse",
        "Accept-Encoding": "gzip, deflate, br",
        "Priority": "u=0, i",
    }

    # 6.7 Thực hiện POST
    resp = requests.post(
        burp0_url,
        headers=burp0_headers,
        cookies=burp0_cookies,
        data=burp0_data,
        proxies={
            "http": "http://localhost:8080",
            "https": "http://localhost:8080",
        },
    )
    return resp.status_code


# --- 7. Chạy 200 lần ---
def run_batch(submissions: int = 200, sleep_between: float = 0.5):
    # Giữ nguyên fbzx (giả định không thay đổi)
    fbzx_static = "6826324207386395251"
    success_count = 0

    for i in range(submissions):
        code = run_one_submission(fbzx_static)
        if code == 200:
            success_count += 1
        else:
            print(f"Submission thứ {i+1} trả về status: {code}")
        # Sleep 0.5s để tránh spam quá nhanh
        time.sleep(sleep_between)

    print(
        f"Đã gửi xong {submissions} submissions. Thành công: {success_count}/{submissions}"
    )


if __name__ == "__main__":
    # Chạy batch 200 submissions:
    run_batch(submissions=1, sleep_between=0.5)
