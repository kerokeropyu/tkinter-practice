import tkinter as tk

root = tk.Tk()
root.title("イベント例")

label = tk.Label(root, text="まだ押されていません")
label.pack()

def on_button():
    label.config(text="ボタンが押されました")

button = tk.Button(root, text="押す", command=on_button)
button.pack()

def on_key(event):
    label.config(text=f"キー {event.keysym} が押されました")

root.bind("<Key>", on_key)  # ウィンドウ全体のキー入力

root.mainloop()
