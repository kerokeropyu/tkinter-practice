import tkinter as tk
from tkinter import ttk, messagebox
import time

# Selenium関連
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

# ---------------------------------------------------------
# 1. Kintone API (ダミー)
# ---------------------------------------------------------
class KintoneClient:
    """
    Kintone APIとの通信を担当するクラス
    """
    def __init__(self, api_token=None, subdomain=None):
        self.api_token = api_token
        self.subdomain = subdomain

    def fetch_survey_data(self, branch_code, employee_id):
        """
        検索条件に基づいてアンケートデータを取得する（モック）
        """
        # ★実際はここで requests.get() 等を行う
        print(f"[API Log] Searching Branch: {branch_code}, Emp: {employee_id}")
        
        # テスト用ダミーデータ
        return [
            {
                "id": 101,
                "branch_name": "大阪梅田支店",
                "emp_name": "田中 太郎",
                "visit_date": "2026-02-06 14:00",
                "customer_voice": "非常に丁寧な対応でした。",
                "satisfaction": 5
            },
            {
                "id": 102,
                "branch_name": "大阪梅田支店",
                "emp_name": "鈴木 次郎",
                "visit_date": "2026-02-07 10:30",
                "customer_voice": "待ち時間が少し長かった。",
                "satisfaction": 3
            },
            {
                "id": 103,
                "branch_name": "神戸三宮支店",
                "emp_name": "佐藤 花子",
                "visit_date": "2026-02-07 16:00",
                "customer_voice": "説明が分かりやすかった。",
                "satisfaction": 4
            }
        ]

# ---------------------------------------------------------
# 2. ブラウザ自動化 (Google検索専用)
# ---------------------------------------------------------
class BrowserAutomation:
    """
    SeleniumでGoogle検索を行うクラス
    """
    def __init__(self):
        self.driver = None

    def start_browser(self):
        """ブラウザを起動していなければ起動する"""
        if self.driver is None:
            # 職場のChromeバージョンに合わせたDriver設定が必要な場合はここに記述
            self.driver = webdriver.Chrome()
    
    def transfer_data(self, data):
        """
        Googleの検索窓に値を放り投げる
        """
        if not self.driver:
            self.start_browser()

        try:
            # Googleを開く
            self.driver.get("https://www.google.com")
            
            # 検索窓を見つける (name="q")
            search_box = self.driver.find_element(By.NAME, "q")
            
            # ★転記する文字列を作成（例：支店名 + 担当者 + 顧客の声）
            # 実際に転記したいフォーマットに合わせて変更してください
            search_query = f"{data['branch_name']} {data['emp_name']} {data['customer_voice']}"
            
            # 入力してEnter
            search_box.clear()
            search_box.send_keys(search_query)
            search_box.send_keys(Keys.RETURN)
            
            print(f"[Selenium Log] Searched for: {search_query}")
            
        except Exception as e:
            print(f"[Error] Selenium operation failed: {e}")
            messagebox.showerror("エラー", f"ブラウザ操作中にエラーが発生しました。\n{e}")

    def close(self):
        if self.driver:
            self.driver.quit()
            self.driver = None

# ---------------------------------------------------------
# 3. 確認用モーダル UI
# ---------------------------------------------------------
class ConfirmationModal(tk.Toplevel):
    """
    詳細確認と転記実行を行うモーダルウィンドウ
    """
    def __init__(self, parent, data, on_confirm):
        super().__init__(parent)
        self.title("転記データの確認")
        self.geometry("400x350")
        self.data = data
        self.on_confirm = on_confirm

        # モーダルを親ウィンドウの中央に配置する工夫（任意）
        self.transient(parent) 
        self.grab_set()

        tk.Label(self, text="以下のデータをGoogleに転記しますか？", font=("", 10, "bold")).pack(pady=15)

        # 詳細情報表示エリア
        info_frame = tk.Frame(self)
        info_frame.pack(pady=5, padx=20, fill="x")

        # 表示したい項目定義
        fields = {
            "支店名": data["branch_name"],
            "担当者": data["emp_name"],
            "来店日時": data["visit_date"],
            "顧客の声": data["customer_voice"],
            "満足度": f"{data['satisfaction']} / 5"
        }

        # グリッド配置
        for i, (label, value) in enumerate(fields.items()):
            tk.Label(info_frame, text=label + ":", anchor="e", width=12, fg="#555").grid(row=i, column=0, sticky="e", pady=2)
            tk.Label(info_frame, text=value, anchor="w", wraplength=200, justify="left").grid(row=i, column=1, sticky="w", padx=10, pady=2)

        # ボタンエリア
        btn_frame = tk.Frame(self)
        btn_frame.pack(side="bottom", pady=20)

        tk.Button(btn_frame, text="キャンセル", command=self.destroy, width=10).pack(side="left", padx=10)
        tk.Button(btn_frame, text="転記実行", command=self.execute_transfer, bg="#4285F4", fg="white", width=10, font=("", 10, "bold")).pack(side="left", padx=10)

    def execute_transfer(self):
        """転記ボタン処理"""
        self.destroy() # モーダルを閉じる
        self.on_confirm(self.data) # 親のコールバックを実行

# ---------------------------------------------------------
# 4. メインアプリ UI
# ---------------------------------------------------------
class SurveyApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("来店アンケート転記ツール (Google版)")
        self.geometry("650x500")

        # インスタンス生成
        self.api_client = KintoneClient(api_token="DUMMY")
        self.bot = BrowserAutomation()

        # UI構築
        self._create_widgets()
        
        # 内部データ保持用
        self.current_data_list = []

    def _create_widgets(self):
        # --- 検索条件エリア ---
        search_frame = tk.LabelFrame(self, text="検索条件", padx=15, pady=15)
        search_frame.pack(fill="x", padx=15, pady=10)

        # 支店コード
        tk.Label(search_frame, text="支店コード(必須):").grid(row=0, column=0, sticky="e")
        self.ent_branch = tk.Entry(search_frame, width=15)
        self.ent_branch.grid(row=0, column=1, padx=5)

        # 社員番号
        tk.Label(search_frame, text="社員番号(必須):").grid(row=0, column=2, sticky="e", padx=(15, 0))
        self.ent_emp = tk.Entry(search_frame, width=15)
        self.ent_emp.grid(row=0, column=3, padx=5)

        # 検索ボタン
        tk.Button(search_frame, text="検索", command=self.search_data, bg="#f0f0f0", width=10).grid(row=0, column=4, padx=20)

        # --- 一覧エリア ---
        list_frame = tk.LabelFrame(self, text="取得データ一覧", padx=10, pady=10)
        list_frame.pack(fill="both", expand=True, padx=15, pady=5)

        columns = ("id", "branch", "name", "date")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=8)
        
        self.tree.heading("id", text="ID")
        self.tree.heading("branch", text="支店名")
        self.tree.heading("name", text="担当者名")
        self.tree.heading("date", text="来店日時")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("branch", width=120)
        self.tree.column("name", width=100)
        self.tree.column("date", width=140)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- アクションエリア ---
        action_frame = tk.Frame(self, pady=15)
        action_frame.pack(fill="x")
        
        tk.Button(action_frame, text="選択行を転記へ進む", command=self.confirm_selection, bg="#aaccff", font=("", 11, "bold"), height=2).pack()

    def search_data(self):
        """検索処理（バリデーション付き）"""
        branch = self.ent_branch.get().strip()
        emp = self.ent_emp.get().strip()

        # ★バリデーション実装箇所
        if not branch or not emp:
            messagebox.showwarning("入力エラー", "「支店コード」と「社員番号」は必須入力です。\n両方を入力してください。")
            return

        # データ取得
        self.current_data_list = self.api_client.fetch_survey_data(branch, emp)

        # 表示更新
        self._refresh_treeview()

    def _refresh_treeview(self):
        # 既存データをクリア
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not self.current_data_list:
            messagebox.showinfo("検索結果", "該当するデータが見つかりませんでした。")
            return

        # データを挿入
        for data in self.current_data_list:
            self.tree.insert("", "end", values=(
                data["id"], 
                data["branch_name"], 
                data["emp_name"], 
                data["visit_date"]
            ))

    def confirm_selection(self):
        """一覧選択チェック後の処理"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("警告", "一覧から転記したいデータを選択してください。")
            return

        # 選択行のIDを取得
        item_values = self.tree.item(selected_item[0], "values")
        selected_id = int(item_values[0])
        
        # IDから元の辞書データを検索
        target_data = next((d for d in self.current_data_list if d["id"] == selected_id), None)

        if target_data:
            ConfirmationModal(self, target_data, on_confirm=self.run_automation)

    def run_automation(self, data):
        """Selenium実行"""
        self.bot.transfer_data(data)
        messagebox.showinfo("完了", "Google検索窓への転記が完了しました。")

if __name__ == "__main__":
    app = SurveyApp()
    app.mainloop()
