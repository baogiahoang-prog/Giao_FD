import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sys
import pygame
import pandas as pd
import ctypes

# --- FIX LỖI MỜ FONT TRÊN WINDOWS ---
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except:
        pass

class FailedDeliveryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Failed Delivery - FollowFD Premium")
        self.root.state('zoomed') 
        
        # Fonts chuẩn hiện đại
        self.header_font = ("Segoe UI", 28, "bold")
        self.stat_font = ("Segoe UI", 12, "bold")
        self.entry_font = ("Segoe UI", 24, "bold")
        self.button_font = ("Segoe UI", 10, "bold")

        if hasattr(sys, '_MEIPASS'):
            self.base_path = sys._MEIPASS
        else:
            self.base_path = os.path.dirname(os.path.abspath(__file__))
            
        self.json_file = os.path.join(self.base_path, "credentials.json.json")
        
        pygame.mixer.init()
        self.snd_co = os.path.join(self.base_path, "co.mp3")
        self.snd_khong = os.path.join(self.base_path, "khong.mp3")
        self.snd_trung = os.path.join(self.base_path, "trung.mp3")

        self.list_check = []      
        self.scanned_data = []    
        self.synced_codes = set()   # các mã "CÓ" đã sync lên Sheet (giữ lại để đối soát dù bảng phải đã xóa)
        self.setup_ui()

    def clean_text(self, text):
        vowel_map = {
            'Á': 'AS', 'À': 'AF', 'Ả': 'AR', 'Ã': 'AX', 'Ạ': 'AJ',
            'Â': 'AA', 'Ấ': 'AAS', 'Ầ': 'AAF', 'Ẩ': 'AAR', 'Ẫ': 'AAX', 'Ậ': 'AAJ',
            'Ă': 'AW', 'Ắ': 'AWS', 'Ằ': 'AWF', 'Ẳ': 'AWR', 'Ẵ': 'AWX', 'Ặ': 'AWJ',
            'É': 'ES', 'È': 'EF', 'Ẻ': 'ER', 'Ẽ': 'EX', 'Ẹ': 'EJ',
            'Ê': 'EE', 'Ế': 'EES', 'Ề': 'EEF', 'Ể': 'EER', 'Ễ': 'EEX', 'Ệ': 'EEJ',
            'Í': 'IS', 'Ì': 'IF', 'Ỉ': 'IR', 'Ĩ': 'IX', 'Ị': 'IJ',
            'Ó': 'OS', 'Ò': 'OF', 'Ỏ': 'OR', 'Õ': 'OX', 'Ọ': 'OJ',
            'Ô': 'OO', 'Ố': 'OOS', 'Ồ': 'OOF', 'Ổ': 'OOR', 'Ỗ': 'OOX', 'Ộ': 'OOJ',
            'Ơ': 'OW', 'Ớ': 'OWS', 'Ờ': 'OWF', 'Ở': 'OWR', 'Ỡ': 'OWX', 'Ợ': 'OWJ',
            'Ú': 'US', 'Ù': 'UF', 'Ủ': 'UR', 'Ũ': 'UX', 'Ụ': 'UJ',
            'Ư': 'UW', 'Ứ': 'UWS', 'Ừ': 'UWF', 'Ử': 'UWR', 'Ữ': 'UWX', 'Ự': 'UWJ',
            'Ý': 'YS', 'Ỳ': 'YF', 'Ỷ': 'YR', 'Ỹ': 'YX', 'Ỵ': 'YJ',
            'Đ': 'DD'
        }
        for char, replacement in vowel_map.items():
            text = text.replace(char, replacement)
        return text
        
    def setup_ui(self):
        shopee_orange = "#EE4D2D"
        bg_light = "#FFFFFF" 
        self.root.configure(bg=bg_light)
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=30)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))
        
        header = tk.Frame(self.root, bg=shopee_orange, height=100)
        header.pack(side="top", fill="x")
        tk.Label(header, text="BÀN GIAO FD", font=self.header_font, fg="white", bg=shopee_orange).pack(pady=15)

        stats_frame = tk.Frame(self.root, bg="#2D2D2D")
        stats_frame.pack(fill="x")
        
        self.lbl_total = tk.Label(stats_frame, text="Tổng đơn: 0", font=self.stat_font, fg="white", bg="#2D2D2D")
        self.lbl_total.pack(side="left", padx=60, pady=15)
        
        self.lbl_scanned = tk.Label(stats_frame, text="Đã quét: 0", font=self.stat_font, fg="#40FF40", bg="#2D2D2D")
        self.lbl_scanned.pack(side="left", padx=60, pady=15)
        
        self.lbl_remain = tk.Label(stats_frame, text="Còn thiếu: 0", font=self.stat_font, fg="#FFD700", bg="#2D2D2D")
        self.lbl_remain.pack(side="left", padx=60, pady=15)

        body = tk.Frame(self.root, bg=bg_light)
        body.pack(fill="both", expand=True, padx=25, pady=20)

        # BÊN TRÁI
        left = tk.LabelFrame(body, text=" DANH SÁCH GỐC ", bg=bg_light, font=("Segoe UI", 11, "bold"), fg="#555")
        left.pack(side="left", fill="both", expand=True, padx=10)

        btn_group = tk.Frame(left, bg=bg_light)
        btn_group.pack(fill="x", pady=10)

        tk.Button(btn_group, text="Upload", command=self.load_list, bg="#6E6E6E", fg="white", font=self.button_font, relief="flat", padx=20).pack(side="left", padx=10)
        tk.Button(btn_group, text="Check", command=self.show_missing_units, bg="#0066CC", fg="white", font=self.button_font, relief="flat", padx=20).pack(side="left", padx=5)
        tk.Button(btn_group, text="Đơn không có", command=self.show_not_found_units, bg="#CC3333", fg="white", font=self.button_font, relief="flat", padx=20).pack(side="left", padx=5)
        
        self.tree_left = ttk.Treeview(left, columns=("STT", "MaDon"), show="headings")
        self.tree_left.heading("STT", text="STT")
        self.tree_left.heading("MaDon", text="Mã Vận Đơn")
        self.tree_left.column("STT", width=70, anchor="center")
        self.tree_left.pack(fill="both", expand=True, padx=10, pady=10)

        # BÊN PHẢI
        right = tk.LabelFrame(body, text=" KHU VỰC QUÉT ", bg=bg_light, font=("Segoe UI", 11, "bold"), fg="#555")
        right.pack(side="right", fill="both", expand=True, padx=10)

        self.entry = tk.Entry(right, font=self.entry_font, justify="center", bd=2, relief="solid", fg=shopee_orange)
        self.entry.pack(pady=20, padx=20, fill="x")
        self.entry.focus_set()
        self.entry.bind('<Return>', self.on_scan)

        self.tree_right = ttk.Treeview(right, columns=("MaDon", "ThoiGian", "KetQua"), show="headings")
        self.tree_right.heading("MaDon", text="Mã Đơn")
        self.tree_right.heading("ThoiGian", text="Thời Gian")
        self.tree_right.heading("KetQua", text="Trạng Thái")
        self.tree_right.pack(fill="both", expand=True, padx=10, pady=10)

        self.btn_submit = tk.Button(self.root, text="Submit", command=self.sync_sheets,
                            bg=shopee_orange, fg="white", font=("Segoe UI", 16, "bold"), pady=15, relief="flat")
        self.btn_submit.pack(side="bottom", fill="x", padx=35, pady=25)

    def update_stats(self):
        total = len(self.list_check)
        scanned_codes = {d[0] for d in self.scanned_data if d[2] == "CÓ"} | self.synced_codes
        scanned_count = len(scanned_codes)
        self.lbl_total.config(text=f"Tổng đơn: {total}")
        self.lbl_scanned.config(text=f"Đã quét thành công: {scanned_count}")
        self.lbl_remain.config(text=f"Còn thiếu: {max(0, total - scanned_count)}")

    def load_list(self):
        path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if not path: return
        try:
            new_codes_raw = []
            dict_df = pd.read_excel(path, sheet_name=None)
            for _, df in dict_df.items():
                if "LMTN" in df.columns:
                    codes = df["LMTN"].astype(str).str.upper().tolist()
                elif len(df.columns) >= 3:
                    codes = df.iloc[:, 2].astype(str).str.upper().tolist()
                else: continue
                new_codes_raw.extend(codes)

            for code in new_codes_raw:
                code = self.clean_text(str(code).strip().upper())
                if code and code != "NAN" and code not in self.list_check:
                    self.list_check.append(code)
                    self.tree_left.insert("", "end", values=(len(self.list_check), code))
            self.update_stats()
            messagebox.showinfo("Message", "Successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")

    def show_missing_units(self):
        if not self.list_check: return
        scanned_set = {d[0] for d in self.scanned_data if d[2] == "CÓ"} | self.synced_codes
        missing_list = [code for code in self.list_check if code not in scanned_set]
        
        top = tk.Toplevel(self.root)
        top.title("Check Missing Units")
        top.geometry("500x600")
        top.configure(bg="white")
        
        tk.Label(top, text=f"MISSING: {len(missing_list)} UNITS", font=("Segoe UI", 14, "bold"), fg="red", bg="white", pady=15).pack()
        tree_miss = ttk.Treeview(top, columns=("STT", "Code"), show="headings")
        tree_miss.heading("STT", text="STT")
        tree_miss.heading("Code", text="Barcode")
        tree_miss.column("STT", width=50, anchor="center")
        for i, code in enumerate(missing_list, 1):
            tree_miss.insert("", "end", values=(i, code))
        tree_miss.pack(fill="both", expand=True, padx=20)
        tk.Button(top, text="Close", command=top.destroy, bg="#333", fg="white", font=("Segoe UI", 11, "bold"), pady=10, relief="flat").pack(fill="x", padx=20, pady=20)

    def show_not_found_units(self):
        # Liệt kê toàn bộ mã đã quét mà có trạng thái "KHÔNG" (không nằm
        # trong danh sách gốc), tách riêng để đối soát / xuất Excel.
        not_found_list = [d for d in self.scanned_data if d[2] == "KHÔNG"]

        top = tk.Toplevel(self.root)
        top.title("Đơn không có trong danh sách")
        top.geometry("550x600")
        top.configure(bg="white")

        tk.Label(top, text=f"KHÔNG CÓ: {len(not_found_list)} ĐƠN", font=("Segoe UI", 14, "bold"), fg="#CC3333", bg="white", pady=15).pack()

        tree_nf = ttk.Treeview(top, columns=("STT", "Code", "ThoiGian"), show="headings")
        tree_nf.heading("STT", text="STT")
        tree_nf.heading("Code", text="Mã Đơn")
        tree_nf.heading("ThoiGian", text="Thời Gian")
        tree_nf.column("STT", width=50, anchor="center")
        for i, d in enumerate(not_found_list, 1):
            tree_nf.insert("", "end", values=(i, d[0], d[1]))
        tree_nf.pack(fill="both", expand=True, padx=20)

        btns = tk.Frame(top, bg="white")
        btns.pack(fill="x", padx=20, pady=20)
        tk.Button(btns, text="Xuất Excel", command=lambda: self.export_not_found(not_found_list),
                  bg="#0066CC", fg="white", font=("Segoe UI", 11, "bold"), pady=10, relief="flat").pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Button(btns, text="Close", command=top.destroy, bg="#333", fg="white", font=("Segoe UI", 11, "bold"), pady=10, relief="flat").pack(side="left", fill="x", expand=True)

    def export_not_found(self, not_found_list):
        if not not_found_list:
            messagebox.showinfo("Message", "Không có đơn nào để xuất")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")],
                                             initialfile="don_khong_co.xlsx")
        if not path: return
        try:
            df = pd.DataFrame(not_found_list, columns=["Mã Đơn", "Thời Gian", "Trạng Thái"])
            df.to_excel(path, index=False)
            messagebox.showinfo("Message", "Successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")

    def play(self, mode):
        try:
            sound_path = getattr(self, f"snd_{mode}", "")
            if os.path.exists(sound_path):
                pygame.mixer.Sound(sound_path).play()
        except: pass

    def on_scan(self, event=None):
        barcode = self.clean_text(self.entry.get().strip().upper())
        if not barcode: return
        now = datetime.datetime.now().strftime("%H:%M:%S")
        # Chỉ coi là "trùng" khi mã này TRƯỚC ĐÓ đã quét và có kết quả "CÓ"
        # (kể cả những mã đã sync lên Sheet rồi và bị xóa khỏi bảng).
        # Đơn "KHÔNG" được quét lại nhiều lần vẫn báo "KHÔNG" như bình thường.
        already_co = barcode in self.synced_codes or \
            any(d[0] == barcode and d[2] == "CÓ" for d in self.scanned_data)
        if already_co:
            self.play("trung")
            self.entry.delete(0, tk.END)
            return 
        status = "CÓ" if barcode in self.list_check else "KHÔNG"
        self.play("co" if status == "CÓ" else "khong")
        self.scanned_data.append([barcode, now, status])
        self.tree_right.insert("", 0, values=[barcode, now, status])
        self.entry.delete(0, tk.END)
        self.update_stats()

    def sync_sheets(self):
        # Chỉ những đơn "CÓ" (khớp danh sách gốc) mới được gửi lên Sheet.
        co_rows = [d for d in self.scanned_data if d[2] == "CÓ"]
        if not co_rows:
            messagebox.showinfo("Message", "Không có đơn 'CÓ' nào để Submit")
            return
        try:
            scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
            creds = ServiceAccountCredentials.from_json_keyfile_name(self.json_file, scope)
            client = gspread.authorize(creds)
            spreadsheet = client.open("FollowFD")
            sheet = spreadsheet.get_worksheet(0)
            rows_to_add = []
            today = datetime.datetime.now().strftime("%d.%m.%Y")
            mail_subj = f"[VNS - SBS] Đơn hàng Cancel trả FD ngày {today}"
            for d in co_rows:
                rows_to_add.append([d[0], d[1], mail_subj])
            sheet.append_rows(rows_to_add)

            # Ghi nhớ các mã CÓ đã sync để vẫn tính đúng "Còn thiếu" sau khi xóa khỏi bảng
            self.synced_codes.update(d[0] for d in co_rows)

            # Chỉ xóa các đơn "CÓ" đã sync khỏi bảng quét; giữ lại đơn "KHÔNG" để đối soát
            self.scanned_data = [d for d in self.scanned_data if d[2] != "CÓ"]
            for item in self.tree_right.get_children():
                values = self.tree_right.item(item, "values")
                if values and values[2] == "CÓ":
                    self.tree_right.delete(item)

            messagebox.showinfo("Message", "Successfully")
            self.update_stats()
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FailedDeliveryApp(root)
    root.mainloop()