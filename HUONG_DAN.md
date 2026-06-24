# HƯỚNG DẪN ĐÓNG GÓI FILE .EXE

## Vì sao không build sẵn .exe cho bạn?
File .exe Windows phải được build TRÊN máy Windows (không build được trên Linux/Mac do
PyInstaller đóng gói theo đúng hệ điều hành đang chạy). Vì vậy bạn cần build trên 1 máy
Windows bất kỳ (chỉ cần build 1 lần), sau đó copy file .exe ra đó sang các máy khác dùng
được luôn, không cần Python trên các máy đó.

## Các bước thực hiện

### Bước 1: Cài Python (nếu máy build chưa có)
Tải tại https://www.python.org/downloads/ — khi cài, nhớ tick chọn "Add Python to PATH".

### Bước 2: Gom các file vào 1 thư mục
Đặt các file sau vào cùng 1 thư mục (ví dụ `C:\FailedDelivery\`):
- delivery_tracker.py
- co.mp3
- khong.mp3
- trung.mp3
- credentials.json.json
- build_exe.bat

### Bước 3: Chạy build_exe.bat
Double-click vào `build_exe.bat`. Script sẽ tự cài các thư viện cần thiết
(pyinstaller, gspread, oauth2client, pygame, pandas, openpyxl) và build ra file .exe.

Quá trình build mất khoảng 1-2 phút. Khi xong, file exe sẽ nằm tại:
```
C:\FailedDelivery\dist\FailedDelivery.exe
```

### Bước 4: Mang sang máy khác dùng
File `FailedDelivery.exe` đã gồm sẵn 3 file mp3 và credentials.json.json bên trong
(nhờ tham số --add-data), nên bạn chỉ cần copy DUY NHẤT file .exe này sang máy khác là
chạy được ngay, không cần copy kèm Python hay file nào khác.

## Lưu ý quan trọng về bảo mật

File `credentials.json.json` chứa private key của Google service account dùng để ghi vào
Google Sheet "FollowFD". Khi bạn đóng gói private key này vào file .exe, bất kỳ ai có file
.exe đó đều có thể trích xuất lại key này (PyInstaller không mã hóa dữ liệu --add-data,
chỉ đơn giản là nhúng kèm). Vì vậy:

- Chỉ đưa file .exe cho người/máy bạn tin tưởng và cần dùng để nhập liệu.
- Vì private key trong file credentials bạn gửi cho tôi trước đó đã hiện ra trong cuộc
  trò chuyện này, bạn nên vào Google Cloud Console > IAM & Admin > Service Accounts,
  xóa (revoke) key cũ này và tạo key mới để thay vào, tránh rủi ro nếu key cũ bị lộ ra ngoài.
- Có thể giới hạn quyền của service account này chỉ ở mức cần thiết (chỉ sheet "FollowFD",
  không cấp toàn quyền Google Drive) để giảm rủi ro nếu file .exe bị phát tán ngoài ý muốn.

## Các thay đổi đã sửa trong delivery_tracker.py

1. Submit không còn xóa mất các đơn "KHÔNG" — chỉ các đơn "CÓ" đã đẩy lên Sheet mới bị
   xóa khỏi bảng quét; đơn "KHÔNG" vẫn còn để bạn đối soát. Nút "Check" (còn thiếu) vẫn
   tính đúng nhờ lưu lại các mã đã sync vào một danh sách riêng trong lúc app đang chạy.
2. Đơn "KHÔNG" khi quét lại lần 2, 3, 4... vẫn báo "KHÔNG" như lần đầu, không còn bị báo
   nhầm thành "TRÙNG". Chỉ đơn đã quét thành "CÓ" trước đó mới bị báo trùng khi quét lại.
3. Thêm nút "Đơn không có" cạnh nút "Check" — bấm vào sẽ hiện bảng riêng liệt kê toàn bộ
   mã đã quét nhưng không có trong danh sách gốc, kèm nút "Xuất Excel" để lưu ra file.
