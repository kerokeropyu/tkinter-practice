import os
import sys
import tkinter as tk
from tkinter import ttk

# 監視対象のファイル（このファイル自身）
WATCH_FILE = __file__


def run_app():
    """実際の Tkinter アプリ本体を起動する関数"""
    root = tk.Tk()
    root.title("社員一覧（ホットリロード練習）")
    root.geometry("500x300")

    # ======================
    # Treeview（一覧）
    # ======================
    columns = ("id", "name", "email")
    tree = ttk.Treeview(root, columns=columns, show="headings")
    tree.pack(fill=tk.BOTH, expand=True)

    # ヘッダー
    tree.heading("id", text="ID")
    tree.heading("name", text="名前")
    tree.heading("email", text="メールアドレス")

    # 列幅
    tree.column("id", width=50, anchor="center")
    tree.column("name", width=120)
    tree.column("email", width=250)

    # ダミーデータ
    data = [
        (1, "山田太郎",   "taro@example.com"),
        (2, "佐藤花子",   "hanako@example.com"),
        (3, "鈴木一郎",   "ichiro@example.com"),
    ]
    for row in data:
        tree.insert("", tk.END, values=row)

    # ======================
    # 行ダブルクリック → 詳細モーダル
    # ======================
    def open_detail_modal(row_values):
        dialog = tk.Toplevel(root)
        dialog.title("詳細123")
        dialog.transient(root)
        dialog.grab_set()

        # ラベルと入力欄
        tk.Label(dialog, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        tk.Label(dialog, text=row_values[0]).grid(row=0, column=1, sticky="w", padx=5, pady=5)

        tk.Label(dialog, text="名前:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        name_var = tk.StringVar(value=row_values[1])
        tk.Entry(dialog, textvariable=name_var).grid(row=1, column=1, sticky="w", padx=5, pady=5)

        tk.Label(dialog, text="メール:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        email_var = tk.StringVar(value=row_values[2])
        tk.Entry(dialog, textvariable=email_var, width=30).grid(
            row=2, column=1, sticky="w", padx=5, pady=5
        )

        def on_ok():
            # 本当はここで DB 更新や Treeview の値更新などを行う
            print("更新:", name_var.get(), email_var.get())
            dialog.destroy()

        def on_cancel():
            dialog.destroy()

        tk.Button(dialog, text="OK", command=on_ok).grid(row=3, column=0, padx=5, pady=10)
        tk.Button(dialog, text="キャンセル", command=on_cancel).grid(
            row=3, column=1, padx=5, pady=10
        )

        root.wait_window(dialog)

    def on_tree_double_click(event):
        item_id = tree.selection()
        if not item_id:
            return
        values = tree.item(item_id[0], "values")
        open_detail_modal(values)

    tree.bind("<Double-1>", on_tree_double_click)

    return root


def main():
    root = run_app()
    try:
        last_mtime = os.path.getmtime(WATCH_FILE)
    except FileNotFoundError:
        last_mtime = None

    def check_reload():
        nonlocal last_mtime
        try:
            mtime = os.path.getmtime(WATCH_FILE)
        except FileNotFoundError:
            # ファイルが一時的に見つからない場合もあるので、少し待って再チェック
            root.after(1000, check_reload)
            return

        if last_mtime is not None and mtime != last_mtime:
            # ファイルが更新された → アプリを再起動
            root.destroy()
            os.execv(sys.executable, [sys.executable] + sys.argv)
        else:
            last_mtime = mtime
            root.after(1000, check_reload)

    # 1秒ごとに自分自身の更新を確認
    root.after(1000, check_reload)
    root.mainloop()


if __name__ == "__main__":
    main()
