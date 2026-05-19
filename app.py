from flask import (
    Flask,
    render_template,
    request,
    send_file
)

from reportlab.pdfgen import canvas

import subprocess

app = Flask(__name__)


# -------- LANGUAGE DETECTION --------

def detect_language(code):

    if (
        "print(" in code
        or "def " in code
        or "for " in code
        or "while " in code
    ):

        return "Python"

    elif "#include" in code:

        return "C/C++"

    elif "public class" in code:

        return "Java"

    return "Unknown"


# -------- PYTHON EXECUTION --------

def run_python(code):

    with open(
        "temp.py",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(code)

    try:

        output = subprocess.check_output(

            ["python", "temp.py"],

            stderr=subprocess.STDOUT,

            timeout=5,

            text=True

        )

        return output

    except Exception as e:

        return str(e)


# -------- PDF --------

def create_pdf(text):

    pdf = canvas.Canvas(
        "report.pdf"
    )

    y = 750

    for line in text.split("\n"):

        pdf.drawString(
            50,
            y,
            line
        )

        y -= 20

    pdf.save()


# -------- HOME --------

@app.route("/")
def home():

    return render_template(

        "index.html",

        result=""
    )


# -------- DOWNLOAD --------

@app.route("/download")
def download():

    return send_file(

        "report.pdf",

        as_attachment=True
    )


# -------- HISTORY --------

@app.route("/history")
def history():

    try:

        with open(

            "history.txt",

            "r",

            encoding="utf-8"

        ) as file:

            data = file.read()

    except:

        data = "No history"

    return render_template(

        "history.html",

        history=data
    )


# -------- DASHBOARD --------

@app.route("/dashboard")
def dashboard():

    try:

        with open(

            "history.txt",

            "r",

            encoding="utf-8"

        ) as file:

            data = file.read()

    except:

        data = ""

    total = data.count(
        "Language:"
    )

    errors = (
        data.count("Error")
        +
        data.count("division by zero")
    )

    success = data.count(
        "No syntax errors"
    )

    python_count = data.count(
        "Python"
    )

    return render_template(

        "dashboard.html",

        total=total,

        errors=errors,

        success=success,

        python_count=python_count
    )


# -------- ANALYZE --------

@app.route(

    "/analyze",

    methods=["POST"]

)

def analyze():

    code = request.form.get(

        "code",

        ""
    )

    uploaded = request.files.get(

        "file"
    )

    if uploaded and uploaded.filename:

        code = uploaded.read().decode(

            "utf-8"
        )

    language = detect_language(

        code
    )

    logic_warning = ""

    if "/0" in code:

        logic_warning += """
⚠ Division by zero detected
"""

    if "while True" in code:

        logic_warning += """
⚠ Infinite loop possible
"""

    if (

        "print(x)" in code

        and "x=" not in code

        and "x =" not in code

    ):

        logic_warning += """
⚠ Variable x may be undefined
"""

    if logic_warning == "":

        logic_warning = """
✅ No runtime issues found
"""

    learning = ""

    if language == "Python":

        if (
            "for "
            in code
            or "while "
            in code
        ):

            learning += "• Loops\n"

        if "def " in code:

            learning += "• Functions\n"

        if "try" in code:

            learning += (
                "• Exception Handling\n"
            )

        if "[" in code:

            learning += (
                "• Lists\n"
            )

        if "/0" in code:

            learning += (
                "• Arithmetic Operations\n"
            )

        if learning == "":

            learning = (
                "• Python Basics"
            )

    result = ""

    if language == "Python":

        try:

            compile(

                code,

                "<string>",

                "exec"
            )

            runtime_output = run_python(

                code
            )

            result = f"""
Language:

Python

No syntax errors found ✅

Runtime Output:

{runtime_output}

Logic Analysis:

{logic_warning}

Learning:

{learning}
"""

        except Exception as e:

            result = f"""
Python Error ❌

{e}
"""

    elif language == "C/C++":

        result = """
Language:

C/C++
"""

    elif language == "Java":

        result = """
Language:

Java
"""

    else:

        result = """
Unknown language
"""

    with open(

        "history.txt",

        "a",

        encoding="utf-8"

    ) as file:

        file.write(

            result
        )

        file.write(

            "\n\n------------------\n\n"
        )

    create_pdf(

        result
    )

    return render_template(

        "index.html",

        result=result
    )


if __name__ == "__main__":

    app.run(
        debug=True
    )