#!/usr/bin/env python3
import json
import argparse
import os
from datetime import datetime

DATA_FILE = os.path.expanduser("~/.monthly_finance.json")


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def record(args):
    data = load_data()
    month = args.month

    expected_savings = args.income - args.expense
    if expected_savings != args.savings:
        diff = args.savings - expected_savings
        print(f"⚠️  提醒：储蓄额和收支差额不符，差额为 {diff}")
        print(f"   收入 - 支出 = {expected_savings}")
        print(f"   输入储蓄 = {args.savings}")

    data[month] = {
        "income": args.income,
        "expense": args.expense,
        "savings": args.savings,
        "notes": args.notes or "",
    }
    save_data(data)
    print(f"已记录 {month} 的财务数据")
    print(f"  收入: {args.income}")
    print(f"  支出: {args.expense}")
    print(f"  储蓄: {args.savings}")
    if args.notes:
        print(f"  备注: {args.notes}")


def list_records(args):
    data = load_data()
    if not data:
        print("暂无记录")
        return

    sorted_months = sorted(data.keys())
    print(f"{'月份':<12}{'收入':<12}{'支出':<12}{'储蓄':<12}{'储蓄率':<12}备注")
    print("-" * 70)
    for month in sorted_months:
        d = data[month]
        income = d["income"]
        savings_rate = (d["savings"] / income * 100) if income > 0 else 0
        print(
            f"{month:<12}{d['income']:<12}{d['expense']:<12}{d['savings']:<12}"
            f"{savings_rate:>.1f}%{'':<6}{d['notes']}"
        )


def draw_ascii_line_chart(data, months, title):
    if not data:
        return

    values = [d[1] for d in data]
    min_val = min(values)
    max_val = max(values)

    if min_val == max_val:
        max_val = min_val + 1

    height = 10
    width = len(months) * 6
    chart = [[" "] * width for _ in range(height + 1)]

    for i, (month, val) in enumerate(data):
        x = i * 6 + 2
        y = height - int((val - min_val) / (max_val - min_val) * height)
        chart[y][x] = "●"
        if y + 1 <= height:
            chart[y + 1][x] = "|"

    print(f"\n{title}")
    print("-" * (width + 10))
    for i, row in enumerate(chart):
        y_label = max_val - (max_val - min_val) * i / height
        print(f"{y_label:>8.0f} │{''.join(row)}")
    print("-" * (width + 10))
    month_line = " " * 9
    for month in months:
        month_line += f"{month[2:]:>6}"
    print(month_line)


def trend(args):
    data = load_data()
    if not data:
        print("暂无记录")
        return

    sorted_months = sorted(data.keys())
    recent_months = sorted_months[-args.months :]

    income_data = [(m, data[m]["income"]) for m in recent_months]
    expense_data = [(m, data[m]["expense"]) for m in recent_months]

    draw_ascii_line_chart(income_data, recent_months, "收入趋势")
    draw_ascii_line_chart(expense_data, recent_months, "支出趋势")


def compare(args):
    data = load_data()
    month1, month2 = args.month1, args.month2

    if month1 not in data:
        print(f"{month1}月暂无记录")
        return
    if month2 not in data:
        print(f"{month2}月暂无记录")
        return

    d1, d2 = data[month1], data[month2]
    print(f"{'项目':<12}{month1:>12}{month2:>12}{'差异':>12}")
    print("-" * 50)

    for key in ["income", "expense", "savings"]:
        v1, v2 = d1[key], d2[key]
        diff = v2 - v1
        pct = (diff / v1 * 100) if v1 != 0 else 0
        name = {"income": "收入", "expense": "支出", "savings": "储蓄"}[key]
        sign = "+" if diff >= 0 else ""
        print(f"{name:<12}{v1:>12}{v2:>12}{sign}{diff:>10} ({sign}{pct:.1f}%)")

    s1 = (d1["savings"] / d1["income"] * 100) if d1["income"] > 0 else 0
    s2 = (d2["savings"] / d2["income"] * 100) if d2["income"] > 0 else 0
    print(f"{'储蓄率':<12}{s1:>10.1f}%{s2:>10.1f}%{s2-s1:>+10.1f}%")


def best(args):
    data = load_data()
    if not data:
        print("暂无记录")
        return

    best_income = max(data.items(), key=lambda x: x[1]["income"])
    best_expense = min(data.items(), key=lambda x: x[1]["expense"])

    def savings_rate(item):
        d = item[1]
        return (d["savings"] / d["income"] * 100) if d["income"] > 0 else 0

    best_savings_rate = max(data.items(), key=savings_rate)

    print(f"收入最高: {best_income[0]} - {best_income[1]['income']}")
    print(f"支出最低: {best_expense[0]} - {best_expense[1]['expense']}")
    print(
        f"储蓄率最高: {best_savings_rate[0]} - {savings_rate(best_savings_rate):.1f}%"
    )


def main():
    parser = argparse.ArgumentParser(description="每月财务复盘工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    record_parser = subparsers.add_parser("record", help="记录某月财务数据")
    record_parser.add_argument("--month", required=True, help="月份 (YYYY-MM)")
    record_parser.add_argument("--income", type=int, required=True, help="收入")
    record_parser.add_argument("--expense", type=int, required=True, help="支出")
    record_parser.add_argument("--savings", type=int, required=True, help="储蓄")
    record_parser.add_argument("--notes", help="备注")

    subparsers.add_parser("list", help="列出所有月份记录")

    trend_parser = subparsers.add_parser("trend", help="显示收支趋势")
    trend_parser.add_argument("--months", type=int, default=6, help="最近N个月")

    compare_parser = subparsers.add_parser("compare", help="对比两个月数据")
    compare_parser.add_argument("month1", help="第一个月份")
    compare_parser.add_argument("month2", help="第二个月份")

    subparsers.add_parser("best", help="显示最佳记录")

    args = parser.parse_args()

    if args.command == "record":
        record(args)
    elif args.command == "list":
        list_records(args)
    elif args.command == "trend":
        trend(args)
    elif args.command == "compare":
        compare(args)
    elif args.command == "best":
        best(args)


if __name__ == "__main__":
    main()
