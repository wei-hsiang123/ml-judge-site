from flask import Flask, request, render_template_string
import subprocess
import tempfile
import os
import sys
import textwrap

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>5-Fold Cross Validation 測資系統</title>
    <style>
        body {
            font-family: Arial, "Microsoft JhengHei", sans-serif;
            margin: 40px;
            background-color: #f7f7f7;
        }
        h1 {
            color: #333;
        }
        textarea {
            width: 100%;
            height: 420px;
            font-family: Consolas, monospace;
            font-size: 15px;
        }
        button {
            margin-top: 15px;
            padding: 10px 20px;
            font-size: 16px;
        }
        .result {
            margin-top: 25px;
            padding: 15px;
            background-color: white;
            border: 1px solid #ccc;
            white-space: pre-wrap;
        }
        .hint {
            background-color: #fff8dc;
            padding: 15px;
            border: 1px solid #ddd;
            margin-bottom: 20px;
        }
        code {
            background-color: #eee;
            padding: 2px 4px;
        }
        pre {
            background-color: #f0f0f0;
            padding: 12px;
            overflow-x: auto;
        }
    </style>
</head>
<body>

<h1>5-Fold Cross Validation 測資系統</h1>

<div class="hint">
    <h2>題目：用廣告費預測銷售量，並做交叉驗證</h2>

    <p>
        某公司想知道「廣告費」和「銷售量」之間的關係。
        請使用 <code>LinearRegression</code> 建立模型，
        並使用 <code>5-fold cross validation</code> 評估模型表現。
    </p>

    <p>請完成以下函數：</p>

    <pre>
def get_cv_score(ad_cost, sales, n_splits):
    ...
    return cv_score
    </pre>

    <p>參數說明：</p>

    <ul>
        <li><code>ad_cost</code>：廣告費資料</li>
        <li><code>sales</code>：銷售量資料</li>
        <li><code>n_splits</code>：KFold 的切分數，本題使用 5</li>
    </ul>

    <p>請回傳：</p>

    <ul>
        <li><code>cv_score</code>：5 次交叉驗證 R² 分數的平均值</li>
    </ul>

    <p>範例測資：</p>

<pre>
data = {
    "ad_cost": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
    "sales": [8, 11, 14, 16, 20, 23, 25, 29, 31, 34,
              38, 40, 43, 47, 49, 52, 56, 58, 61, 65]
}

n_splits = 5
</pre>

    <p>此時平均 R² 約為：</p>

<pre>
0.9980704107707663
</pre>

    <p>
        注意：請使用：
    </p>

<pre>
LinearRegression()
KFold(n_splits=n_splits, shuffle=True, random_state=42)
cross_val_score(..., scoring="r2")
</pre>

</div>

<form method="POST">
    <textarea name="code">{{ code }}</textarea>
    <br>
    <button type="submit">送出程式碼</button>
</form>

{% if result %}
<div class="result">
{{ result }}
</div>
{% endif %}

</body>
</html>
"""


DEFAULT_CODE = """import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score

def get_cv_score(ad_cost, sales, n_splits):
    data = {
        "ad_cost": ad_cost,
        "sales": sales
    }

    df = pd.DataFrame(data)

    X = df[["___"]]  # 請填空
    y = df["___"]  # 請填空

    model = LinearRegression()

    kf = KFold(
        n_splits=___,      # 請填空
        shuffle=___,       # 請填空
        random_state=___   # 請填空
    )

    scores = cross_val_score(
        ___,               # 請填空：模型
        ___,               # 請填空：X
        ___,               # 請填空：y
        cv=___,            # 請填空：KFold
        scoring="___"      # 請填空
    )

    cv_score = scores.___()  # 請填空

    return cv_score
"""


def judge_code(user_code):
    with tempfile.TemporaryDirectory() as tmpdir:
        student_path = os.path.join(tmpdir, "student.py")
        runner_path = os.path.join(tmpdir, "runner.py")

        with open(student_path, "w", encoding="utf-8") as f:
            f.write(user_code)

        runner_code = r'''
import math
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score

try:
    import student
except Exception as e:
    print("程式載入失敗")
    print("錯誤訊息:", e)
    raise SystemExit


def get_correct_answer(ad_cost, sales, n_splits):
    df = pd.DataFrame({
        "ad_cost": ad_cost,
        "sales": sales
    })

    X = df[["ad_cost"]]
    y = df["sales"]

    model = LinearRegression()

    kf = KFold(
        n_splits=n_splits,
        shuffle=True,
        random_state=42
    )

    scores = cross_val_score(
        model,
        X,
        y,
        cv=kf,
        scoring="r2"
    )

    return scores.mean()


tests = [
    {
        "ad_cost": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                    11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
        "sales": [8, 11, 14, 16, 20, 23, 25, 29, 31, 34,
                  38, 40, 43, 47, 49, 52, 56, 58, 61, 65],
        "n_splits": 5
    },
    {
        "ad_cost": [2, 3, 5, 7, 11, 13, 17, 19, 23, 29,
                    31, 37, 41, 43, 47, 53, 59, 61, 67, 71],
        "sales": [12, 14, 19, 25, 31, 35, 45, 46, 58, 70,
                  73, 90, 99, 101, 111, 126, 139, 146, 158, 167],
        "n_splits": 5
    },
    {
        "ad_cost": [5, 8, 9, 12, 15, 16, 20, 22, 25, 30,
                    32, 35, 37, 40, 44, 48, 50, 53, 56, 60],
        "sales": [20, 24, 29, 31, 36, 40, 43, 49, 52, 59,
                  63, 66, 72, 76, 81, 88, 91, 97, 101, 108],
        "n_splits": 5
    }
]

TOL = 1e-4

if not hasattr(student, "get_cv_score"):
    print("錯誤：找不到 get_cv_score 函數")
    raise SystemExit

passed_count = 0

for i, test in enumerate(tests, start=1):
    ad_cost = test["ad_cost"]
    sales = test["sales"]
    n_splits = test["n_splits"]

    correct_answer = get_correct_answer(ad_cost, sales, n_splits)

    try:
        student_answer = student.get_cv_score(
            ad_cost,
            sales,
            n_splits
        )
    except Exception as e:
        print(f"第 {i} 筆測資執行錯誤")
        print("錯誤訊息:", e)
        raise SystemExit

    try:
        student_answer = float(student_answer)
    except Exception:
        print(f"第 {i} 筆測資錯誤")
        print("請回傳一個數值，也就是平均 R²")
        print("不要回傳 scores、list、tuple 或 DataFrame")
        raise SystemExit

    if not math.isclose(student_answer, correct_answer, rel_tol=TOL, abs_tol=TOL):
        print(f"第 {i} 筆測資錯誤")
        print("你的平均 R²:", student_answer)
        print("正確平均 R²:", correct_answer)
        raise SystemExit

    passed_count += 1
    print(f"第 {i} 筆測資通過")
    print("你的平均 R²:", student_answer)
    print("正確平均 R²:", correct_answer)
    print()

print(f"結果：{passed_count} / {len(tests)} 筆測資通過")
'''


        with open(runner_path, "w", encoding="utf-8") as f:
            f.write(textwrap.dedent(runner_code))

        try:
            result = subprocess.run(
                [sys.executable, runner_path],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=60
            )

            output = result.stdout

            if result.returncode != 0 and result.stderr:
                output += "\n錯誤訊息：\n" + result.stderr

            return output

        except subprocess.TimeoutExpired:
            return "執行超時：程式可能有無限迴圈或跑太久。"


@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    code = DEFAULT_CODE

    if request.method == "POST":
        code = request.form.get("code", "")
        result = judge_code(code)

    return render_template_string(HTML, code=code, result=result)


if __name__ == "__main__":
    print("準備啟動 Flask")
    app.run(host="127.0.0.1", port=5000, debug=True)