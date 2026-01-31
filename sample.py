import tkinter as tk

root = tk.Tk()          # メインウィンドウ作成
root.title("はじめてのTkinter")  # タイトル

# ラベル
label = tk.Label(root, text="名前を入力してください：")

# テキスト入力
entry = tk.Entry(root)

# ボタンを押したときの処理
def on_click():
    name = entry.get()
    label.config(text=f"こんにちは、{name} さん！")

button = tk.Button(root, text="実行", command=on_click)

# レイアウト（配置）
label.pack()
# entry.pack()
button.pack()
entry.pack()

root.mainloop()         # イベントループ開始
