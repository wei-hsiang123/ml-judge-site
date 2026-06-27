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
    <title>Linear Regression 測資系統</title>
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
    </style>
</head>
<body>

<h1>Linear Regression 測資系統</h1>

<div class="hint">
    <h2>題目：用廣告費預測銷售量</h2>

    <p>
        某公司想知道「廣告費」和「銷售量」之間的關係。
        請使用 Linear Regression 建立模型，並預測新的廣告費所對應的銷售量。
    </p>

    <p>請完成以下函數：</p>

    <pre>
def linear_regression_predict(ad_cost, sales, new_ad_cost):
    ...
    return coef, intercept, prediction
    </pre>

    <p>參數說明：</p>

    <ul>
        <li><code>ad_cost</code>：廣告費資料，例如 [1, 2, 3, 4, 5, 6]</li>
        <li><code>sales</code>：銷售量資料，例如 [8, 11, 14, 16, 20, 23]</li>
        <li><code>new_ad_cost</code>：想要預測的新廣告費</li>
    </ul>

    <p>請回傳三個值：</p>

    <ul>
        <li><code>coef</code>：模型的斜率</li>
        <li><code>intercept</code>：模型的截距</li>
        <li><code>prediction</code>：模型對新廣告費的預測結果</li>
    </ul>

    <p>範例：</p>

<pre>
data = {
    "ad_cost": [1, 2, 3, 4, 5, 6],
    "sales": [8, 11, 14, 16, 20, 23]
}

new_ad_cost = 7
</pre>

<p>此時模型應回傳：</p>

<pre>
correct_coef = 2.9714285714285715
correct_intercept = 4.933333333333334
correct_prediction = 25.733333333333334
</pre>

    <p>
        注意：請使用 <code>LinearRegression()</code> 建立模型，
        並使用 <code>model.fit(X, y)</code> 訓練模型。
    </p>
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

def linear_regression_predict(ad_cost, sales, new_ad_cost):
    data = {
        "ad_cost": ad_cost,
        "sales": sales
    }

    df = pd.DataFrame(data)

    X = df[["___"]]  # 請填空
    y = df["___"]  # 請填空

    model = LinearRegression()
    model.fit(___, ___)  # 請填空

    coef = model.___[0]  # 請填空
    intercept = model.___  # 請填空
    prediction = model.predict([[___]])[0]  # 請填空

    return coef, intercept, prediction
"""


def judge_code(user_code):
    with tempfile.TemporaryDirectory() as tmpdir:
        student_path = os.path.join(tmpdir, "student.py")
        runner_path = os.path.join(tmpdir, "runner.py")

        with open(student_path, "w", encoding="utf-8") as f:
            f.write(user_code)

        runner_code = r'''
import math

try:
    import student
except Exception as e:
    print("程式載入失敗")
    print("錯誤訊息:", e)
    raise SystemExit


tests = [
    {
        "ad_cost": [1, 2, 3, 4, 5, 6],
        "sales": [8, 11, 14, 16, 20, 23],
        "new_ad_cost": 7,
        "correct_coef": 2.9714285714285715,
        "correct_intercept": 4.933333333333334,
        "correct_prediction": 25.733333333333334
    },
    {
        "ad_cost": [2, 4, 6, 8],
        "sales": [10, 20, 30, 40],
        "new_ad_cost": 10,
        "correct_coef": 5.0,
        "correct_intercept": 0.0,
        "correct_prediction": 50.0
    },
    {
        "ad_cost": [1, 3, 5, 7],
        "sales": [5, 9, 13, 17],
        "new_ad_cost": 9,
        "correct_coef": 2.0,
        "correct_intercept": 3.0,
        "correct_prediction": 21.0
    }
]

TOL = 1e-4

if not hasattr(student, "linear_regression_predict"):
    print("錯誤：找不到 linear_regression_predict 函數")
    raise SystemExit

passed_count = 0

for i, test in enumerate(tests, start=1):
    ad_cost = test["ad_cost"]
    sales = test["sales"]
    new_ad_cost = test["new_ad_cost"]

    try:
        student_result = student.linear_regression_predict(
            ad_cost, sales, new_ad_cost
        )
    except Exception as e:
        print(f"第 {i} 筆測資執行錯誤")
        print("錯誤訊息:", e)
        raise SystemExit

    if not isinstance(student_result, tuple) or len(student_result) != 3:
        print(f"第 {i} 筆測資錯誤")
        print("請回傳三個值：coef, intercept, prediction")
        raise SystemExit

    student_coef, student_intercept, student_prediction = student_result

    correct_coef = test["correct_coef"]
    correct_intercept = test["correct_intercept"]
    correct_prediction = test["correct_prediction"]

    student_coef = float(student_coef)
    student_intercept = float(student_intercept)
    student_prediction = float(student_prediction)

    if not math.isclose(student_coef, correct_coef, rel_tol=TOL, abs_tol=TOL):
        print(f"第 {i} 筆測資 coef 錯誤")
        print("你的 coef:", student_coef)
        print("正確 coef:", correct_coef)
        raise SystemExit

    if not math.isclose(student_intercept, correct_intercept, rel_tol=TOL, abs_tol=TOL):
        print(f"第 {i} 筆測資 intercept 錯誤")
        print("你的 intercept:", student_intercept)
        print("正確 intercept:", correct_intercept)
        raise SystemExit

    if not math.isclose(student_prediction, correct_prediction, rel_tol=TOL, abs_tol=TOL):
        print(f"第 {i} 筆測資 prediction 錯誤")
        print("你的 prediction:", student_prediction)
        print("正確 prediction:", correct_prediction)
        raise SystemExit

    passed_count += 1
    print(f"第 {i} 筆測資通過")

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