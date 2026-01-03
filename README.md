# 📻 Book Speaker - AI Radio

> **"Vibe Coding" Project** - Được xây dựng thông qua sự phối hợp nhịp nhàng giữa Con người và AI Agent (Google DeepMind) sử dụng phương pháp **BMAD** (Brainstorming - Modeling - Architecture - Development).

## 📖 Giới thiệu

**Book Speaker** là ứng dụng biến các file sách PDF khô khan thành trải nghiệm "Radio Sách nói" sống động. Không chỉ đơn thuần là chuyển văn bản thành giọng nói (TTS), ứng dụng tập trung vào trải nghiệm người dùng với giọng đọc AI tiếng Việt tự nhiên, ngắt nghỉ hợp lý và giao diện dòng lệnh (TUI) cực "chất" cho các lập trình viên.

## 🚀 Tính năng nổi bật

-   **Giọng đọc AI Tự nhiên**: Sử dụng công nghệ Neural TTS của Edge (Microsoft) với 2 giọng đọc chất lượng cao:
    -   👩 **Hoài My** (Nữ miền Bắc - Trầm ấm).
    -   👨 **Nam Minh** (Nam miền Bắc - Truyền cảm).
-   **Giao diện TUI (Textual)**: Giao diện Terminal modern, hỗ trợ chuột, phím tắt và Command Palette (`Ctrl+P`).
-   **Smart Navigation**:
    -   Tự động lưu vị trí (Page/Sentence) để nghe tiếp lần sau.
    -   Chuyển trang Next/Prev dễ dàng.
    -   Pause/Resume mượt mà.
-   **Xử lý văn bản thông minh**: Thuật toán làm sạch PDF, nối từ bị ngắt dòng và tách câu chuẩn xác cho tiếng Việt.

## 🛠️ Công nghệ sử dụng

Dự án được triển khai dựa trên kiến trúc **Clean Architecture** & **Async Pipeline**:

-   **Language**: Python 3.10+
-   **Core**: `asyncio` (Producer-Consumer Pattern).
-   **UI**: `Textual` (Modern TUI Framework).
-   **Adapter Layer**:
    -   `PyMuPDF (Fitz)`: PDF Parsing siêu tốc.
    -   `edge-tts`: Cloud-free Neural TTS.
    -   `pydub`: Xử lý âm thanh.
    -   `FFmpeg`: Backend phát nhạc.

## ⚙️ Cài đặt & Sử dụng

### Yêu cầu trước
1.  **Python 3.10+**
2.  **FFmpeg**: Cần cài đặt và thêm vào PATH hệ thống (để xử lý audio).

### Bước 1: Clone & Cài đặt
```bash
git clone https://github.com/ThangDuc3101/book-speaker.git
cd book-speaker

# Tạo môi trường ảo (Khuyên dùng)
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Cài thư viện
pip install -r requirements.txt
```

### Bước 2: Chạy ứng dụng
```bash
python main.py
```

### 🎮 Hướng dẫn sử dụng
-   **Load Book**: Nhấn nút `LOAD BOOK` để chọn file PDF từ máy.
-   **Start/Pause**: Nhấn nút `START READING` hoặc phím `Space`.
-   **Đổi giọng**: Chọn giọng ở menu dropdown phía trên.
-   **Command Palette**: Nhấn `Ctrl+P` để mở menu lệnh nhanh.

---
*Project by ThangDuc3101 & AI Agent.*
