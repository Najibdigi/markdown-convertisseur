from flask import Flask, render_template, request
import re

app = Flask(__name__)

def markdown_to_html(markdown_text):
    html_lines = []
    lines = markdown_text.splitlines()
    in_blockquote = False
    in_list = False

    def format_inline(text):
        text = re.sub(r"\*\*(.*?)\*\*", r'<span style="color: #7b2689"><strong>\1</strong></span>', text)
        text = re.sub(r"\*(.*?)\*", r'<em>\1</em>', text)
        return text

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("## ") and not stripped.startswith("### "):
            if in_list:
                html_lines.append("</ul>")
                in_list = False
            if in_blockquote:
                html_lines.append("</blockquote>")
                in_blockquote = False
            html_lines.append(f"<h2>{stripped[3:].strip()}</h2>")
            continue

        if stripped.startswith("### "):
            if in_list:
                html_lines.append("</ul>")
                in_list = False
            if in_blockquote:
                html_lines.append("</blockquote>")
                in_blockquote = False
            html_lines.append(f"<h3>{stripped[4:].strip()}</h3>")
            continue

        if stripped.startswith("> **À retenir**"):
            if in_list:
                html_lines.append("</ul>")
                in_list = False
            if in_blockquote:
                html_lines.append("</blockquote>")
            html_lines.append("<blockquote>")
            html_lines.append('<p><span style="color: #7b2689"><strong>À retenir</strong></span></p>')
            in_blockquote = True
            continue

        if in_blockquote and stripped.startswith(">"):
            html_lines.append(f"<p>{format_inline(stripped[1:].strip())}</p>")
            continue

        if in_blockquote and not stripped.startswith(">"):
            html_lines.append("</blockquote>")
            in_blockquote = False

        if stripped.startswith("* "):
            if not in_list:
                html_lines.append("<ul>")
                in_list = True
            html_lines.append(f"<li>{format_inline(stripped[2:].strip())}</li>")
            continue
        else:
            if in_list:
                html_lines.append("</ul>")
                in_list = False

        if stripped:
            html_lines.append(f"<p>{format_inline(line.strip())}</p>")

    if in_list:
        html_lines.append("</ul>")
    if in_blockquote:
        html_lines.append("</blockquote>")

    return "\n".join(html_lines)

@app.route("/", methods=["GET", "POST"])
def index():
    markdown_input = ""
    html_output = ""
    if request.method == "POST":
        markdown_input = request.form.get("markdown", "")
        html_output = markdown_to_html(markdown_input)
    return render_template("index.html", markdown=markdown_input, html=html_output)

if __name__ == "__main__":
    app.run(debug=True)
