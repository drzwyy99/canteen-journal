# -*- coding: utf-8 -*-
"""
校园档口记账本 v1.0
面向校园食堂档口经营者的本地桌面记账工具。
功能：登记每笔交易、按日期查询、当日汇总、本地数据留存。
依赖：Python 自带 tkinter，无需安装第三方库。
数据：保存在同目录 journal_data.json，关闭程序后不丢失。
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "journal_data.json"


# ---------- 数据读写 ----------
def load_data():
    """从本地 JSON 文件读取历史交易记录；文件不存在则返回空账本。"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"records": []}


def save_data(data):
    """把当前账本写回本地 JSON 文件，保证关闭程序后数据留存。"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


data = load_data()


class CanteenJournalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("校园档口记账本 v1.0")
        self.root.geometry("760x540")

        # 三个标签页：记一笔 / 流水查询 / 全部记录
        notebook = ttk.Notebook(root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.frame_add = ttk.Frame(notebook)
        notebook.add(self.frame_add, text="记一笔")
        self.build_add_frame(self.frame_add)

        self.frame_query = ttk.Frame(notebook)
        notebook.add(self.frame_query, text="流水查询")
        self.build_query_frame(self.frame_query)

        self.frame_all = ttk.Frame(notebook)
        notebook.add(self.frame_all, text="全部记录")
        self.build_all_frame(self.frame_all)

    # ---------- 标签页 1：记一笔 ----------
    def build_add_frame(self, frame):
        ttk.Label(frame, text="品名/菜品").grid(row=0, column=0, padx=6, pady=8, sticky="w")
        self.var_item = tk.StringVar()
        ttk.Entry(frame, textvariable=self.var_item, width=40).grid(row=0, column=1, padx=6, pady=8)

        ttk.Label(frame, text="金额（元）").grid(row=1, column=0, padx=6, pady=8, sticky="w")
        self.var_amount = tk.StringVar()
        ttk.Entry(frame, textvariable=self.var_amount, width=40).grid(row=1, column=1, padx=6, pady=8)

        ttk.Label(frame, text="收款方式").grid(row=2, column=0, padx=6, pady=8, sticky="w")
        self.var_method = tk.StringVar()
        ttk.Combobox(
            frame, textvariable=self.var_method,
            values=["现金", "微信", "支付宝", "饭卡"], width=38
        ).grid(row=2, column=1, padx=6, pady=8)

        ttk.Label(frame, text="备注（可空）").grid(row=3, column=0, padx=6, pady=8, sticky="w")
        self.var_note = tk.StringVar()
        ttk.Entry(frame, textvariable=self.var_note, width=40).grid(row=3, column=1, padx=6, pady=8)

        ttk.Button(frame, text="保存这笔记录", command=self.add_record).grid(
            row=4, column=0, columnspan=2, pady=14
        )

    def add_record(self):
        item = self.var_item.get().strip()
        amount_text = self.var_amount.get().strip()
        method = self.var_method.get().strip()
        note = self.var_note.get().strip()

        # 校验：品名必填，金额必须是数字
        if not item:
            messagebox.showwarning("提示", "品名/菜品不能为空！")
            return
        try:
            amount = round(float(amount_text), 2)
            if amount < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("提示", "金额必须是不小于 0 的数字！")
            return

        record = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "item": item,
            "amount": amount,
            "method": method if method else "未标注",
            "note": note,
        }
        data["records"].append(record)
        save_data(data)
        messagebox.showinfo("成功", "记录已保存，关闭程序后不会丢失！")

        # 清空输入框，方便下一笔
        self.var_item.set("")
        self.var_amount.set("")
        self.var_method.set("")
        self.var_note.set("")
        self.refresh_all()

    # ---------- 标签页 2：流水查询（按日期） ----------
    def build_query_frame(self, frame):
        ttk.Label(frame, text="选择日期：").grid(row=0, column=0, padx=6, pady=8, sticky="w")
        self.var_date = tk.StringVar()
        ttk.Entry(frame, textvariable=self.var_date, width=16).grid(row=0, column=1, padx=6, pady=8)
        ttk.Label(frame, text="格式 YYYY-MM-DD").grid(row=0, column=2, padx=4, pady=8)
        ttk.Button(frame, text="查询当日", command=self.query_by_date).grid(row=0, column=3, padx=6)

        self.query_tree = ttk.Treeview(
            frame, columns=("time", "item", "amount", "method", "note"),
            show="headings", height=12
        )
        self.query_tree.heading("time", text="时间")
        self.query_tree.heading("item", text="品名")
        self.query_tree.heading("amount", text="金额(元)")
        self.query_tree.heading("method", text="收款方式")
        self.query_tree.heading("note", text="备注")
        self.query_tree.column("time", width=130)
        self.query_tree.column("item", width=150)
        self.query_tree.column("amount", width=90)
        self.query_tree.column("method", width=90)
        self.query_tree.column("note", width=150)
        self.query_tree.grid(row=1, column=0, columnspan=4, padx=6, pady=6)

        self.var_summary = tk.StringVar(value="当日笔数：0　当日合计：0.00 元")
        ttk.Label(frame, textvariable=self.var_summary).grid(row=2, column=0, columnspan=4, pady=8)

    def query_by_date(self):
        day = self.var_date.get().strip()
        for row in self.query_tree.get_children():
            self.query_tree.delete(row)
        total = 0.0
        count = 0
        for r in data["records"]:
            if day == "" or r["date"] == day:
                self.query_tree.insert(
                    "", tk.END,
                    values=(r["time"], r["item"], r["amount"], r["method"], r["note"])
                )
                total += r["amount"]
                count += 1
        self.var_summary.set(f"当日笔数：{count}　当日合计：{total:.2f} 元")

    # ---------- 标签页 3：全部记录 ----------
    def build_all_frame(self, frame):
        self.all_tree = ttk.Treeview(
            frame, columns=("time", "item", "amount", "method", "note"),
            show="headings", height=14
        )
        self.all_tree.heading("time", text="时间")
        self.all_tree.heading("item", text="品名")
        self.all_tree.heading("amount", text="金额(元)")
        self.all_tree.heading("method", text="收款方式")
        self.all_tree.heading("note", text="备注")
        self.all_tree.column("time", width=130)
        self.all_tree.column("item", width=150)
        self.all_tree.column("amount", width=90)
        self.all_tree.column("method", width=90)
        self.all_tree.column("note", width=150)
        self.all_tree.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

    def refresh_all(self):
        """刷新全部记录列表（记一笔后调用）。"""
        for row in self.all_tree.get_children():
            self.all_tree.delete(row)
        for r in data["records"]:
            self.all_tree.insert(
                "", tk.END,
                values=(r["time"], r["item"], r["amount"], r["method"], r["note"])
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = CanteenJournalApp(root)
    app.refresh_all()
    root.mainloop()
#（注：内容由AI生成）
