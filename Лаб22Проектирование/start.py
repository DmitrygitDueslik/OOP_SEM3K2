# start.py — запускает make_lab22.py и сохраняет документ даже при сбое
import os
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "make_lab22.py")

ns = {"__file__": SRC, "__name__": "__main__"}
try:
    with open(SRC, encoding="utf-8") as f:
        text = f.read()
    exec(compile(text, SRC, "exec"), ns)
    print("Скрипт отработал полностью.")
except Exception:
    err = traceback.format_exc()
    print(err)
    with open(os.path.join(HERE, "error.txt"), "w", encoding="utf-8") as f:
        f.write(err)
    print("Текст ошибки сохранён в error.txt")
    doc = ns.get("doc")
    if doc is not None:
        out = os.path.join(HERE, "Lab22_chastichno.docx")
        doc.save(out)
        print("Сохранён частичный документ:", out)