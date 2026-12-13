# -*- coding: utf-8 -*-
"""
Лабораторная работа №21. Асинхронное программирование. Вариант 5
Оформление идентично лабораторным №18-№20.
Запуск:  pip install python-docx  ->  python make_lab21.py
"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

DOC_NAME   = "Lab21_Async_Variant5.docx"
FONT_TEXT  = "Times New Roman"
FONT_CODE  = "Consolas"
SIZE_TEXT  = 14
SIZE_CODE  = 10
SIZE_TABLE = 12
CODE_BG    = "F4F4F4"
CODE_EDGE  = "CCCCCC"
OUT_EDGE   = "808080"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin, sec.right_margin = Cm(3), Cm(1.5)
sec.top_margin, sec.bottom_margin = Cm(2), Cm(2)


def force_font(style, name, size, bold=None):
    style.font.name = name
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


normal = doc.styles["Normal"]
force_font(normal, FONT_TEXT, SIZE_TEXT)
pf = normal.paragraph_format
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
pf.first_line_indent = Cm(1.25)
pf.line_spacing = 1.5
pf.space_before = Pt(0)
pf.space_after = Pt(6)

for name, size, centered in (("Heading 1", 18, True), ("Heading 2", 16, False), ("Heading 3", 14, False)):
    st = doc.styles[name]
    force_font(st, FONT_TEXT, size, bold=True)
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.font.italic = False
    hpf = st.paragraph_format
    hpf.alignment = WD_ALIGN_PARAGRAPH.CENTER if centered else WD_ALIGN_PARAGRAPH.LEFT
    hpf.first_line_indent = Cm(0)
    hpf.line_spacing = 1.5
    hpf.space_before = Pt(14)
    hpf.space_after = Pt(8)
    hpf.keep_with_next = True

for sname in ("Код", "Вывод"):
    st = doc.styles.add_style(sname, WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = normal
    force_font(st, FONT_CODE, SIZE_CODE)
    spf = st.paragraph_format
    spf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    spf.first_line_indent = Cm(0)
    spf.left_indent = Cm(0)
    spf.line_spacing = 1.0
    spf.space_before = Pt(4)
    spf.space_after = Pt(10)
    spf.widow_control = False

force_font(doc.styles["Footer"], FONT_TEXT, 12)


def shade(par, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    par._p.get_or_add_pPr().append(shd)


def border(par, color):
    pbdr = OxmlElement("w:pBdr")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6")
        el.set(qn("w:space"), "6")
        el.set(qn("w:color"), color)
        pbdr.append(el)
    par._p.get_or_add_pPr().append(pbdr)


def title(lines):
    for line in lines:
        par = doc.add_paragraph()
        par.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.space_after = Pt(4)
        par.add_run(line).bold = True
        par.runs[0].font.size = Pt(18)
    doc.add_paragraph()


def h(level, text):
    doc.add_heading(text, level=level)


def p(text):
    doc.add_paragraph(text)


def lead(bold_part, text):
    par = doc.add_paragraph()
    par.add_run(bold_part).bold = True
    par.add_run(text)


def label(text):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_before = Pt(6)
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.keep_with_next = True
    par.add_run(text).bold = True


def code(text):
    par = doc.add_paragraph(style="Код")
    border(par, CODE_EDGE)
    shade(par, CODE_BG)
    par.add_run(text.strip("\n"))


def out(text):
    par = doc.add_paragraph(style="Вывод")
    border(par, OUT_EDGE)
    par.add_run(text.strip("\n"))


def numbered(items):
    for i, text in enumerate(items, 1):
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.75)
        par.paragraph_format.first_line_indent = Cm(-0.75)
        par.paragraph_format.line_spacing = 1.5
        par.add_run(f"{i}. ")
        par.add_run(text)


def qa(num, question, answer):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.75)
    par.paragraph_format.first_line_indent = Cm(-0.75)
    par.paragraph_format.keep_with_next = True
    par.add_run(f"{num}. {question}").bold = True
    ans = doc.add_paragraph(answer)
    ans.paragraph_format.left_indent = Cm(0.75)
    ans.paragraph_format.first_line_indent = Cm(0)
    ans.paragraph_format.space_after = Pt(8)


def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, text in enumerate(headers):
        fill_cell(t.rows[0].cells[i], text, bold=True)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            fill_cell(cells[i], text)
    doc.add_paragraph()


def fill_cell(cell, text, bold=False):
    par = cell.paragraphs[0]
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.line_spacing = 1.0
    par.paragraph_format.space_after = Pt(2)
    par.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = par.add_run(text)
    run.bold = bold
    run.font.name = FONT_TEXT
    run.font.size = Pt(SIZE_TABLE)


def page_numbers():
    par = sec.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.first_line_indent = Cm(0)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), " PAGE ")
    run = OxmlElement("w:r")
    txt = OxmlElement("w:t")
    txt.text = "1"
    run.append(txt)
    fld.append(run)
    par._p.append(fld)


# ======================= СОДЕРЖИМОЕ ОТЧЁТА =======================
title(["Лабораторная работа №21", "Асинхронное программирование", "Вариант 5"])

h(2, "Цель работы")
p("Изучить основы асинхронного программирования в C#. Научиться использовать ключевые слова async и await "
  "для создания асинхронных методов, работать с классами Task и Task<T> для выполнения длительных операций "
  "без блокировки основного потока. Освоить асинхронную генерацию последовательностей через "
  "IAsyncEnumerable и await foreach, параллельный запуск нескольких асинхронных операций методом "
  "Task.WhenAll и отмену операций через CancellationToken — на примере заданий варианта 5.")

h(2, "Теоретическая основа, необходимая для выполнения варианта")

h(3, "1. Асинхронность и многопоточность — не одно и то же")
p("Асинхронное программирование — подход, при котором длительная операция не блокирует текущий поток: "
  "поток освобождается и занимается другой работой, а когда операция завершается, выполнение метода "
  "продолжается с того же места. Многопоточность (лабораторная №19) и TPL (лабораторная №20) решают другую "
  "задачу — считать быстрее, задействуя несколько ядер. Асинхронность же решает задачу «не простаивать», "
  "пока идёт ожидание: чтение файла, запрос к сети, задержка.")
p("Ключевое различие видно на задержках: Thread.Sleep(1000) усыпляет поток на секунду — он ничего не "
  "делает; await Task.Delay(1000) освобождает поток на секунду, и в это время он может выполнять другие "
  "задачи. Никакой новый поток для Task.Delay не создаётся: работает таймер, а продолжение метода "
  "ставится в очередь пула потоков.")
table(["Асинхронность", "Многопоточность"], [
    ["Не создаёт новые потоки (для операций ожидания)", "Создаёт новые потоки или занимает потоки пула"],
    ["Подходит для I/O-интенсивных задач", "Подходит для CPU-интенсивных задач"],
    ["Меньше накладных расходов", "Больше накладных расходов"],
    ["Проще синхронизация: код между await идёт последовательно", "Сложнее синхронизация: нужны lock, Interlocked"],
])

h(3, "2. Ключевые слова async и await")
p("Модификатор async сообщает компилятору, что метод содержит асинхронный код и должен быть превращён в "
  "конечный автомат. Оператор await применяется к задаче: он приостанавливает выполнение метода до "
  "завершения задачи, но не блокирует поток — управление возвращается вызывающему коду. Когда задача "
  "завершается, метод продолжается со следующей строки, причём в консольном приложении продолжение может "
  "выполняться уже на другом потоке пула.")
code(r"""
public async Task MyMethodAsync()
{
    await Task.Delay(1000);            // поток свободен эту секунду
    Console.WriteLine("Прошла секунда");
}

public async Task<int> CalculateAsync(int x, int y)
{
    await Task.Delay(100);             // имитация длительной операции
    return x + y;                      // результат попадёт в Task<int>
}
""")
p("Правила использования: метод с async должен содержать хотя бы один await (иначе компилятор выдаст "
  "предупреждение CS1998 и метод выполнится синхронно); возвращать он должен Task, Task<T> или void, "
  "причём async void допустим только для обработчиков событий — его исключения нельзя поймать, а "
  "завершение нельзя дождаться; имена асинхронных методов принято заканчивать суффиксом Async. "
  "Точка входа тоже может быть асинхронной: static async Task Main().")

h(3, "3. Task, Task<T> и комбинаторы задач")
p("Task представляет асинхронную операцию без результата, Task<T> — операцию, возвращающую значение типа "
  "T. Задачи можно создавать готовыми (Task.FromResult), запускать вычисление в пуле потоков (Task.Run), "
  "получать задачу-таймер (Task.Delay) и объединять: WhenAll ждёт все задачи, WhenAny — первую завершившуюся.")
table(["Член класса Task", "Назначение"], [
    ["Task.Run(...)", "Запустить вычисление в пуле потоков — для CPU-нагрузки"],
    ["Task.Delay(мс)", "Асинхронная задержка, не блокирующая поток"],
    ["Task.WhenAll(...)", "Задача, завершающаяся после всех переданных задач; возвращает массив результатов"],
    ["Task.WhenAny(...)", "Задача, завершающаяся после первой завершившейся; возвращает саму эту задачу"],
    ["Task.FromResult(значение)", "Готовая задача с указанным результатом"],
    ["Status, IsCompleted", "Состояние задачи: WaitingForActivation, Running, RanToCompletion, Faulted, Canceled"],
    ["IsFaulted, IsCanceled, Exception", "Завершилась ли с ошибкой / отменой; исключение AggregateException"],
])
p("Важная деталь: у задач, созданных асинхронными методами (async Task), состояние обычно "
  "WaitingForActivation, а не Running — такие задачи не планируются на потоке целиком, они «оживают» "
  "только в моменты между await. Состояние Running типично для задач, созданных через Task.Run.")

h(3, "4. Асинхронные последовательности: IAsyncEnumerable и await foreach")
p("Обычный метод возвращает всю коллекцию сразу — придётся ждать, пока она соберётся целиком. Асинхронный "
  "поток IAsyncEnumerable<T> выдаёт элементы по одному, и между элементами можно делать await: например, "
  "генерировать очередное число Фибоначчи с задержкой. Такой метод пишется с yield return и await внутри, "
  "а потребляется циклом await foreach. Именно этот приём используется в первом задании варианта 5.")
code(r"""
static async IAsyncEnumerable<long> FibonacciAsync(int count, int delayMs)
{
    long a = 0, b = 1;
    for (int i = 0; i < count; i++)
    {
        await Task.Delay(delayMs);     // пауза между числами, поток не блокируется
        yield return a;                // отдаём очередное число потребителю
        long next = a + b;
        a = b;
        b = next;
    }
}

await foreach (long value in FibonacciAsync(10, 100))
    Console.Write(value + " ");
""")

h(3, "5. Параллельный запуск, отмена и обработка исключений")
p("Если написать await подряд, операции выполнятся последовательно: вторая начнётся только после первой. "
  "Чтобы запустить их параллельно, сначала создают все задачи (вызовы асинхронных методов без await), а "
  "затем один раз ждут Task.WhenAll. Общее время при этом равно времени самой长 длительной операции, а не "
  "сумме времён.")
code(r"""
// Последовательно: 1000 + 1000 = 2000 мс
await WorkAsync(1000);
await WorkAsync(1000);

// Параллельно: около 1000 мс
Task t1 = WorkAsync(1000);
Task t2 = WorkAsync(1000);
await Task.WhenAll(t1, t2);
""")
p("Исключения в асинхронных методах ловятся обычным try/catch вокруг await: в отличие от Parallel.For, "
  "await распаковывает AggregateException и пробрасывает исходное исключение. Отмена кооперативная: "
  "CancellationTokenSource выдаёт токен, который передают в метод и в Task.Delay; снаружи вызывают "
  "cts.Cancel() или cts.CancelAfter(2000), а внутри ловят OperationCanceledException. Метод "
  "ConfigureAwait(false) указывает, что возвращаться в исходный контекст синхронизации не нужно — в "
  "консольных приложениях контекста и так нет, а в GUI и библиотеках это снижает риск взаимной блокировки.")

h(2, "Подготовка проекта в Visual Studio 2026")
numbered([
    "Открыть Visual Studio 2026 → «Создать проект» → «Консольное приложение» (Console App, .NET).",
    "Имя проекта, например Lab21_Async, целевая платформа — .NET 8.0 (или более новая LTS).",
    "Пакеты NuGet не нужны: Task, IAsyncEnumerable, CancellationTokenSource входят в стандартную библиотеку "
    "(System.Threading.Tasks и System.Collections.Generic), Stopwatch — в System.Diagnostics.",
    "Точку входа сделать асинхронной: static async Task Main(). Начиная с C# 7.1 это поддерживается, и "
    "весь код заданий можно писать прямо в Main с await.",
    "Каждое задание оформлять отдельным методом и вызывать из Main через await, закомментируя остальные, "
    "либо создать отдельный проект на задание.",
    "Запускать Ctrl+F5 (без отладки). Помнить: время в миллисекундах, порядок строк и номера потоков "
    "меняются от запуска к запуску, а сами числовые результаты (числа Фибоначчи, суммы, факториалы) "
    "всегда одинаковы.",
])

h(2, "Примеры решения типовых задач")

h(3, "Задача 1: Создание простого асинхронного метода")
p("Создать асинхронный метод, который имитирует длительную операцию с помощью Task.Delay. Продемонстрировать, "
  "что основной поток не блокируется.")
code(r"""
using System;
using System.Threading.Tasks;

class Program
{
    static async Task Main()
    {
        Console.WriteLine("Создание простого асинхронного метода\n");
        Console.WriteLine($"Главный поток начал работу. ID: {Environment.CurrentManagedThreadId}");
        Console.WriteLine($"Время старта: {DateTime.Now:T}\n");

        Console.WriteLine("Запуск асинхронного метода LongOperationAsync...");
        Task longTask = LongOperationAsync();      // вызов БЕЗ await: задача пошла, управление вернулось

        Console.WriteLine("\nГлавный поток продолжает работу, пока выполняется асинхронный метод...");
        for (int i = 1; i <= 5; i++)
        {
            Console.WriteLine($"Главный поток: выполняю работу {i}/5");
            await Task.Delay(600);                 // асинхронная задержка, поток не блокируется
        }

        Console.WriteLine("\nОжидание завершения асинхронного метода...");
        await longTask;

        Console.WriteLine($"\nГлавный поток завершил работу. ID: {Environment.CurrentManagedThreadId}");
        Console.WriteLine($"Время окончания: {DateTime.Now:T}");
    }

    static async Task LongOperationAsync()
    {
        Console.WriteLine($"Асинхронный метод начал работу. Поток ID: {Environment.CurrentManagedThreadId}");
        for (int i = 1; i <= 8; i++)
        {
            await Task.Delay(500);                 // во время задержки поток свободен
            Console.WriteLine($"Асинхронный метод: шаг {i}/8 завершен " +
                              $"(поток ID: {Environment.CurrentManagedThreadId})");
        }
        Console.WriteLine($"Асинхронный метод завершил работу. Поток ID: {Environment.CurrentManagedThreadId}");
    }
}
""")
label("Ожидаемый результат выполнения (один из возможных вариантов):")
out(r"""
Создание простого асинхронного метода

Главный поток начал работу. ID: 1
Время старта: 14:22:05

Запуск асинхронного метода LongOperationAsync...
Асинхронный метод начал работу. Поток ID: 1

Главный поток продолжает работу, пока выполняется асинхронный метод...
Главный поток: выполняю работу 1/5
Асинхронный метод: шаг 1/8 завершен (поток ID: 4)
Главный поток: выполняю работу 2/5
Асинхронный метод: шаг 2/8 завершен (поток ID: 4)
Главный поток: выполняю работу 3/5
Асинхронный метод: шаг 3/8 завершен (поток ID: 5)
Главный поток: выполняю работу 4/5
Асинхронный метод: шаг 4/8 завершен (поток ID: 4)
Главный поток: выполняю работу 5/5
Асинхронный метод: шаг 5/8 завершен (поток ID: 5)

Ожидание завершения асинхронного метода...
Асинхронный метод: шаг 6/8 завершен (поток ID: 5)
Асинхронный метод: шаг 7/8 завершен (поток ID: 4)
Асинхронный метод: шаг 8/8 завершен (поток ID: 4)
Асинхронный метод завершил работу. Поток ID: 4

Главный поток завершил работу. ID: 4
Время окончания: 14:22:09
""")
lead("Пояснение: ",
     "Асинхронный метод вызывается без await, поэтому он доходит до первого await Task.Delay и сразу "
     "возвращает управление в Main — дальше оба метода работают «одновременно», чередуя шаги: главный "
     "каждые 600 мс, асинхронный каждые 500 мс. Всего программа работает около 4 секунд (8 шагов по "
     "500 мс), а не 3 + 4 = 7 секунд, как было бы при последовательном ожидании. Обратите внимание на "
     "номера потоков: метод начинается на потоке 1, а продолжается на потоках пула (4, 5) — после await "
     "поток может смениться, и даже Main в конце печатает уже не 1. Это нормально для консольного "
     "приложения, где нет контекста синхронизации. Если заменить Task.Delay на Thread.Sleep, чередование "
     "исчезнет: потоки будут真正地 простаивать.")

h(3, "Задача 2: Параллельное выполнение нескольких асинхронных задач")
p("Создать несколько асинхронных задач, выполняющихся параллельно, и дождаться их завершения с помощью "
  "Task.WhenAll. Продемонстрировать также использование Task.WhenAny.")
code(r"""
using System;
using System.Collections.Generic;
using System.Threading.Tasks;

class Program
{
    static async Task Main()
    {
        Console.WriteLine("Параллельное выполнение нескольких асинхронных задач\n");

        // --- Демонстрация 1: Task.WhenAll ---
        Console.WriteLine("Демонстрация 1: Task.WhenAll (ожидание всех задач)\n");
        List<Task> tasks = new List<Task>
        {
            SimulateWorkAsync("Задача A", 3),
            SimulateWorkAsync("Задача B", 5),
            SimulateWorkAsync("Задача C", 2),
            SimulateWorkAsync("Задача D", 4)
        };
        Console.WriteLine("Все задачи запущены параллельно...\n");

        DateTime start = DateTime.Now;
        await Task.WhenAll(tasks);                 // ждём ВСЕ задачи одним await
        TimeSpan elapsed = DateTime.Now - start;
        Console.WriteLine($"\nВсе задачи завершены! Общее время: {elapsed.TotalSeconds:F1} сек");
        Console.WriteLine("Самая длительная задача шла 5 секунд, и общее время тоже ~5 сек.\n");
        Console.WriteLine(new string('-', 60) + "\n");

        // --- Демонстрация 2: Task.WhenAny ---
        Console.WriteLine("Демонстрация 2: Task.WhenAny (ожидание первой завершенной задачи)\n");
        Task<int> task1 = SimulateWorkWithResultAsync("Задача 1", 4, 100);
        Task<int> task2 = SimulateWorkWithResultAsync("Задача 2", 2, 200);
        Task<int> task3 = SimulateWorkWithResultAsync("Задача 3", 3, 300);
        Task<int> task4 = SimulateWorkWithResultAsync("Задача 4", 5, 400);
        Console.WriteLine("Задачи запущены...\n");

        Task<int> firstCompleted = await Task.WhenAny(task1, task2, task3, task4);
        int firstResult = await firstCompleted;    // задача уже завершена, await не ждёт
        Console.WriteLine($"Первая завершенная задача вернула результат: {firstResult}");

        Console.WriteLine("\nСтатусы задач в этот момент:");
        Console.WriteLine($"Задача 1: {task1.Status}");
        Console.WriteLine($"Задача 2: {task2.Status}");
        Console.WriteLine($"Задача 3: {task3.Status}");
        Console.WriteLine($"Задача 4: {task4.Status}");

        await Task.WhenAll(task1, task2, task3, task4);
        Console.WriteLine("\nВсе задачи завершены.");
    }

    static async Task SimulateWorkAsync(string taskName, int seconds)
    {
        Console.WriteLine($"{taskName}: старт (время выполнения: {seconds} сек)");
        for (int i = 1; i <= seconds; i++)
        {
            await Task.Delay(1000);
            Console.WriteLine($"{taskName}: прошло {i} сек");
        }
        Console.WriteLine($"{taskName}: завершена!");
    }

    static async Task<int> SimulateWorkWithResultAsync(string taskName, int seconds, int result)
    {
        Console.WriteLine($"{taskName}: старт (время выполнения: {seconds} сек, результат: {result})");
        for (int i = 1; i <= seconds; i++)
        {
            await Task.Delay(1000);
            Console.WriteLine($"{taskName}: прошло {i} сек");
        }
        Console.WriteLine($"{taskName}: завершена!");
        return result;
    }
}
""")
label("Ожидаемый результат выполнения (порядок строк внутри одной секунды может отличаться):")
out(r"""
Параллельное выполнение нескольких асинхронных задач

Демонстрация 1: Task.WhenAll (ожидание всех задач)

Задача A: старт (время выполнения: 3 сек)
Задача B: старт (время выполнения: 5 сек)
Задача C: старт (время выполнения: 2 сек)
Задача D: старт (время выполнения: 4 сек)
Все задачи запущены параллельно...

Задача A: прошло 1 сек
Задача B: прошло 1 сек
Задача C: прошло 1 сек
Задача D: прошло 1 сек
Задача A: прошло 2 сек
Задача B: прошло 2 сек
Задача C: прошло 2 сек
Задача C: завершена!
Задача D: прошло 2 сек
Задача A: прошло 3 сек
Задача A: завершена!
Задача B: прошло 3 сек
Задача D: прошло 3 сек
Задача B: прошло 4 сек
Задача D: прошло 4 сек
Задача D: завершена!
Задача B: прошло 5 сек
Задача B: завершена!

Все задачи завершены! Общее время: 5,0 сек
Самая длительная задача шла 5 секунд, и общее время тоже ~5 сек.

------------------------------------------------------------

Демонстрация 2: Task.WhenAny (ожидание первой завершенной задачи)

Задача 1: старт (время выполнения: 4 сек, результат: 100)
Задача 2: старт (время выполнения: 2 сек, результат: 200)
Задача 3: старт (время выполнения: 3 сек, результат: 300)
Задача 4: старт (время выполнения: 5 сек, результат: 400)
Задачи запущены...

Задача 1: прошло 1 сек
Задача 2: прошло 1 сек
Задача 3: прошло 1 сек
Задача 4: прошло 1 сек
Задача 2: прошло 2 сек
Задача 2: завершена!
Первая завершенная задача вернула результат: 200

Статусы задач в этот момент:
Задача 1: WaitingForActivation
Задача 2: RanToCompletion
Задача 3: WaitingForActivation
Задача 4: WaitingForActivation
Задача 1: прошло 2 сек
Задача 3: прошло 2 сек
Задача 4: прошло 2 сек
Задача 3: прошло 3 сек
Задача 3: завершена!
Задача 1: прошло 3 сек
Задача 4: прошло 3 сек
Задача 1: прошло 4 сек
Задача 1: завершена!
Задача 4: прошло 4 сек
Задача 4: прошло 5 сек
Задача 4: завершена!

Все задачи завершены.
""")
lead("Пояснение: ",
     "Все четыре задачи создаются до первого await, поэтому стартуют практически одновременно, и общее "
     "время равно самой长 длительной задаче (5 секунд), а не сумме 3 + 5 + 2 + 4 = 14 секунд. "
     "Task.WhenAny возвращает не результат, а саму первую завершившуюся задачу — здесь это Задача 2 "
     "(2 секунды), и её результат 200. Статусы остальных задач в этот момент WaitingForActivation, а не "
     "Running: асинхронные методы не привязаны к потоку целиком и «оживают» только между await. "
     "WhenAny не отменяет остальные задачи — они продолжают работать, поэтому в конце стоит "
     "Task.WhenAll, чтобы дождаться их всех.")

h(2, "Индивидуальное задание (вариант 5)")
numbered([
    "Создайте метод, который асинхронно генерирует последовательность чисел Фибоначчи до заданного N "
    "с задержкой между числами.",
    "Запустите генерацию для двух разных N параллельно и выведите результаты.",
])
lead("Разбор задания. ",
     "Метод FibonacciAsync реализован как асинхронный поток IAsyncEnumerable<long>: он выдаёт числа "
     "оператором yield return, а перед каждым числом делает await Task.Delay — поток при этом не "
     "блокируется. Потребляется такой метод циклом await foreach. Под N понимается количество "
     "генерируемых чисел последовательности (0, 1, 1, 2, 3, …). Для второго задания запускаются две "
     "генерации с разными N (12 и 18); каждая собирает свои числа в список, а Task.WhenAll дожидается "
     "обеих и возвращает массив результатов. Общее время получается равным времени более длинной "
     "генерации, а не сумме времён.")

h(3, "Задание 1 и 2. Асинхронная генерация чисел Фибоначчи и параллельный запуск")
code(r"""
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading.Tasks;

class Program
{
    // Асинхронный поток: числа выдаются по одному, между ними - задержка
    static async IAsyncEnumerable<long> FibonacciAsync(int count, int delayMs)
    {
        long a = 0, b = 1;
        for (int i = 0; i < count; i++)
        {
            await Task.Delay(delayMs);      // пауза между числами, поток свободен
            yield return a;                 // отдаём очередное число
            long next = a + b;
            a = b;
            b = next;
        }
    }

    // Обёртка для параллельного запуска: собирает поток в список и замеряет время
    static async Task<List<long>> CollectAsync(string name, int count, int delayMs)
    {
        Console.WriteLine($"  {name}: старт, будет {count} чисел");
        Stopwatch sw = Stopwatch.StartNew();
        List<long> result = new List<long>();
        await foreach (long value in FibonacciAsync(count, delayMs))
            result.Add(value);
        sw.Stop();
        Console.WriteLine($"  {name}: готово за {sw.ElapsedMilliseconds} мс");
        return result;
    }

    static long Sum(List<long> numbers)
    {
        long total = 0;
        foreach (long n in numbers) total += n;
        return total;
    }

    static async Task Main()
    {
        Console.WriteLine("=== ВАРИАНТ 5: асинхронная генерация чисел Фибоначчи ===\n");

        // ===== Задание 1: одна генерация с задержкой между числами =====
        Console.WriteLine("Задание 1. Первые 10 чисел Фибоначчи с задержкой 100 мс:");
        List<long> first = new List<long>();
        await foreach (long value in FibonacciAsync(10, 100))
        {
            first.Add(value);
            Console.Write(value + " ");
        }
        Console.WriteLine();
        Console.WriteLine($"Сумма: {Sum(first)}\n");

        // ===== Задание 2: две генерации параллельно =====
        Console.WriteLine("Задание 2. Две генерации параллельно:");
        Stopwatch total = Stopwatch.StartNew();
        Task<List<long>> genA = CollectAsync("Генератор A (N=12)", 12, 100);
        Task<List<long>> genB = CollectAsync("Генератор B (N=18)", 18, 100);
        List<long>[] results = await Task.WhenAll(genA, genB);   // ждём обе
        total.Stop();

        Console.WriteLine();
        Console.WriteLine($"Генератор A: {string.Join(", ", results[0])}");
        Console.WriteLine($"  количество: {results[0].Count}, сумма: {Sum(results[0])}, " +
                          $"последнее: {results[0][results[0].Count - 1]}");
        Console.WriteLine($"Генератор B: {string.Join(", ", results[1])}");
        Console.WriteLine($"  количество: {results[1].Count}, сумма: {Sum(results[1])}, " +
                          $"последнее: {results[1][results[1].Count - 1]}");

        Console.WriteLine($"\nОбщее время параллельного запуска: {total.ElapsedMilliseconds} мс");
        Console.WriteLine($"Последовательный запуск занял бы: ~{(12 + 18) * 100} мс");
    }
}
""")
label("Ожидаемый результат выполнения (миллисекунды могут отличаться):")
out(r"""
=== ВАРИАНТ 5: асинхронная генерация чисел Фибоначчи ===

Задание 1. Первые 10 чисел Фибоначчи с задержкой 100 мс:
0 1 1 2 3 5 8 13 21 34
Сумма: 88

Задание 2. Две генерации параллельно:
  Генератор A (N=12): старт, будет 12 чисел
  Генератор B (N=18): старт, будет 18 чисел
  Генератор A (N=12): готово за 1213 мс
  Генератор B (N=18): готово за 1815 мс

Генератор A: 0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89
  количество: 12, сумма: 232, последнее: 89
Генератор B: 0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597
  количество: 18, сумма: 4180, последнее: 1597

Общее время параллельного запуска: 1816 мс
Последовательный запуск занял бы: ~3000 мс
""")
lead("Пояснение: ",
     "Метод с IAsyncEnumerable не возвращает готовый список: он выдаёт числа по одному, и потребитель "
     "получает их прямо в момент генерации — в задании 1 числа печатаются с интервалом 100 мс. Внутри "
     "такого метода можно свободно сочетать await и yield return, что недоступно обычному итератору "
     "IEnumerable. Во втором задании оба вызова CollectAsync выполняются без await, поэтому генерации "
     "идут одновременно, и общее время (≈1816 мс) равно времени более длинной из них, а не сумме "
     "1200 + 1800 = 3000 мс. Task.WhenAll для задач с результатом возвращает массив результатов в том "
     "же порядке, в котором задачи были переданы, — поэтому вывод детерминирован. Суммы проверяются "
     "тождеством F0 + F1 + … + Fn = F(n+2) − 1: для 10 чисел это F11 − 1 = 89 − 1 = 88, для 12 — "
     "F13 − 1 = 233 − 1 = 232, для 18 — F19 − 1 = 4181 − 1 = 4180.")

h(2, "Задачи повышенной трудности")
p("Из пяти предложенных задач повышенной трудности ниже разобраны три, демонстрирующие разные приёмы "
  "асинхронного программирования: параллельный запуск разнородных операций с замером времени через "
  "Task.WhenAll, ограничение числа одновременно выполняемых задач семафором SemaphoreSlim и отмену "
  "группы задач через CancellationTokenSource. Задачи 2 (обработчик с приоритетами) и 3 (вычисление "
  "числа Пи методом Монте-Карло) строятся на тех же приёмах — очередь задач, WhenAll и Task.Run для "
  "вычислительной нагрузки.")

h(3, "Задача 1. Асинхронный калькулятор")
p("Создайте программу, которая выполняет несколько математических операций асинхронно. Реализуйте "
  "асинхронные методы для вычисления факториала, возведения в степень и вычисления суммы ряда. Запустите "
  "все три операции параллельно и выведите результаты. Добавьте отображение времени выполнения каждой "
  "операции и общего времени.")
code(r"""
using System;
using System.Diagnostics;
using System.Threading.Tasks;

class Program
{
    // Универсальная обёртка: замеряет время одной операции
    static async Task<(string Name, long Result, long Ms)> RunOperationAsync(
        string name, Func<long> work, int delayMs)
    {
        Stopwatch sw = Stopwatch.StartNew();
        await Task.Delay(delayMs);            // имитация длительной подготовки/ожидания
        long result = await Task.Run(work);   // само вычисление - в пуле потоков
        sw.Stop();
        return (name, result, sw.ElapsedMilliseconds);
    }

    static long Factorial(int n)
    {
        long value = 1;
        for (int i = 2; i <= n; i++) value *= i;
        return value;
    }

    static long Power(int basis, int exponent)
    {
        long value = 1;
        for (int i = 0; i < exponent; i++) value *= basis;
        return value;
    }

    static long SumSeries(int n)
    {
        long value = 0;
        for (int i = 1; i <= n; i++) value += i;
        return value;
    }

    static async Task Main()
    {
        Console.WriteLine("=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 1: асинхронный калькулятор ===\n");
        Console.WriteLine("Запускаем три операции параллельно...\n");

        Stopwatch total = Stopwatch.StartNew();
        Task<(string, long, long)> t1 = RunOperationAsync("Факториал 20", () => Factorial(20), 500);
        Task<(string, long, long)> t2 = RunOperationAsync("Степень 7^12", () => Power(7, 12), 300);
        Task<(string, long, long)> t3 = RunOperationAsync("Сумма 1..1000000", () => SumSeries(1000000), 700);
        var results = await Task.WhenAll(t1, t2, t3);
        total.Stop();

        Console.WriteLine($"{"Операция",-22}{"Результат",-26}Время");
        long sumMs = 0;
        foreach (var r in results)
        {
            Console.WriteLine($"{r.Item1,-22}{r.Item2,-26}{r.Item3} мс");
            sumMs += r.Item3;
        }

        Console.WriteLine($"\nОбщее время: {total.ElapsedMilliseconds} мс");
        Console.WriteLine($"Сумма времён операций: {sumMs} мс");
        Console.WriteLine($"Выигрыш от параллельного запуска: " +
                          $"{sumMs / (double)total.ElapsedMilliseconds:F2} раза");
    }
}
""")
label("Ожидаемый результат выполнения (миллисекунды могут отличаться):")
out(r"""
=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 1: асинхронный калькулятор ===

Запускаем три операции параллельно...

Операция              Результат                 Время
Факториал 20          2432902008176640000       512 мс
Степень 7^12          13841287201               311 мс
Сумма 1..1000000      500000500000              714 мс

Общее время: 716 мс
Сумма времён операций: 1537 мс
Выигрыш от параллельного запуска: 2,15 раза
""")
lead("Пояснение: ",
     "Три операции стартуют до первого await, поэтому идут одновременно, и общее время (≈716 мс) "
     "определяется самой长 длительной из них, а не суммой 1537 мс. Внутри обёртки сочетаются два разных "
     "механизма: Task.Delay имитирует ожидание (поток свободен), а Task.Run выносит само вычисление в "
     "пул потоков — это правильный приём для процессорной нагрузки, потому что чистый async не ускоряет "
     "вычисления. Результаты проверены: 20! = 2 432 902 008 176 640 000 (умещается в long), "
     "7^12 = 13 841 287 201, сумма 1..1 000 000 = 1 000 000 · 1 000 001 / 2 = 500 000 500 000. "
     "Task.WhenAll возвращает результаты в порядке переданных задач, поэтому таблица всегда одинакова.")

h(3, "Задача 4. Асинхронный пул задач с ограничением")
p("Создайте систему асинхронной обработки задач с ограничением на количество одновременно выполняемых "
  "задач. Реализуйте очередь задач и механизм, который запускает не более 3 задач одновременно. При "
  "завершении задачи из очереди берётся следующая. Выводите информацию о выполняемых и ожидающих задачах.")
code(r"""
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading;
using System.Threading.Tasks;

class Program
{
    private const int Limit = 3;        // не более 3 задач одновременно
    private const int Count = 9;        // всего задач в очереди
    private const int WorkMs = 300;     // длительность каждой задачи

    private static int active = 0;      // сколько выполняется прямо сейчас
    private static int finished = 0;    // сколько уже завершено

    static async Task RunLimitedAsync(int id, SemaphoreSlim gate)
    {
        Console.WriteLine($"  [очередь] Задача {id} ждёт свободный слот");
        await gate.WaitAsync();                       // асинхронное ожидание слота
        try
        {
            int now = Interlocked.Increment(ref active);
            Console.WriteLine($"  [старт  ] Задача {id} (активных: {now}, " +
                              $"осталось в очереди: {Count - finished - now})");
            await Task.Delay(WorkMs);                 // имитация работы
            Interlocked.Decrement(ref active);
            int done = Interlocked.Increment(ref finished);
            Console.WriteLine($"  [готово ] Задача {id}, всего завершено: {done}/{Count}");
        }
        finally
        {
            gate.Release();                           // освобождаем слот для следующей
        }
    }

    static async Task Main()
    {
        Console.WriteLine("=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 4: пул с ограничением ===\n");
        Console.WriteLine($"Задач в очереди: {Count}, одновременно выполняется не более {Limit}\n");

        SemaphoreSlim gate = new SemaphoreSlim(Limit);
        List<Task> tasks = new List<Task>();
        Stopwatch sw = Stopwatch.StartNew();
        for (int i = 1; i <= Count; i++)
            tasks.Add(RunLimitedAsync(i, gate));      // все задачи создаются сразу

        await Task.WhenAll(tasks);
        sw.Stop();
        gate.Dispose();

        Console.WriteLine($"\nВсе {Count} задач завершены за {sw.ElapsedMilliseconds} мс");
        Console.WriteLine($"Без ограничения было бы ~{WorkMs} мс, " +
                          $"последовательно ~{Count * WorkMs} мс");
    }
}
""")
label("Ожидаемый результат выполнения (порядок строк внутри «волны» может отличаться):")
out(r"""
=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 4: пул с ограничением ===

Задач в очереди: 9, одновременно выполняется не более 3

  [очередь] Задача 1 ждёт свободный слот
  [старт  ] Задача 1 (активных: 1, осталось в очереди: 8)
  [очередь] Задача 2 ждёт свободный слот
  [старт  ] Задача 2 (активных: 2, осталось в очереди: 7)
  [очередь] Задача 3 ждёт свободный слот
  [старт  ] Задача 3 (активных: 3, осталось в очереди: 6)
  [очередь] Задача 4 ждёт свободный слот
  [очередь] Задача 5 ждёт свободный слот
  [очередь] Задача 6 ждёт свободный слот
  [очередь] Задача 7 ждёт свободный слот
  [очередь] Задача 8 ждёт свободный слот
  [очередь] Задача 9 ждёт свободный слот
  [готово ] Задача 1, всего завершено: 1/9
  [старт  ] Задача 4 (активных: 3, осталось в очереди: 5)
  [готово ] Задача 2, всего завершено: 2/9
  [старт  ] Задача 5 (активных: 3, осталось в очереди: 4)
  [готово ] Задача 3, всего завершено: 3/9
  [старт  ] Задача 6 (активных: 3, осталось в очереди: 3)
  [готово ] Задача 4, всего завершено: 4/9
  [старт  ] Задача 7 (активных: 3, осталось в очереди: 2)
  [готово ] Задача 5, всего завершено: 5/9
  [старт  ] Задача 8 (активных: 3, осталось в очереди: 1)
  [готово ] Задача 6, всего завершено: 6/9
  [старт  ] Задача 9 (активных: 3, осталось в очереди: 0)
  [готово ] Задача 7, всего завершено: 7/9
  [готово ] Задача 8, всего завершено: 8/9
  [готово ] Задача 9, всего завершено: 9/9

Все 9 задач завершены за 921 мс
Без ограничения было бы ~300 мс, последовательно ~2700 мс
""")
lead("Пояснение: ",
     "SemaphoreSlim(Limit) — это счётчик свободных «слотов»: WaitAsync асинхронно ждёт, пока слот "
     "освободится, и уменьшает счётчик, а Release возвращает слот обратно. Все девять задач создаются "
     "сразу, но реально работают только три — остальные висят на await gate.WaitAsync(), не занимая "
     "потоков. Release обязательно помещают в finally, иначе при исключении слот будет потерян и "
     "очередь остановится. Девять задач по 300 мс при ограничении 3 выполняются тремя «волнами» — "
     "около 900 мс, что и видно в замере. Счётчики active и finished меняются через Interlocked, "
     "поскольку к ним обращаются разные потоки пула.")

h(3, "Задача 5. Асинхронный пул задач с отменой")
p("Создайте систему асинхронного пула задач. Пользователь может добавлять задачи в пул, запускать их, "
  "приостанавливать и отменять. Реализуйте возможность отмены всех задач через CancellationTokenSource. "
  "Выводите информацию о состоянии каждой задачи (ожидает, выполняется, завершена, отменена).")
code(r"""
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

class Program
{
    // Задача выполняется шагами по 250 мс и на каждом шаге проверяет отмену
    static async Task<string> WorkAsync(int id, int totalMs, CancellationToken token)
    {
        try
        {
            for (int elapsed = 0; elapsed < totalMs; elapsed += 250)
            {
                token.ThrowIfCancellationRequested();   // кооперативная проверка
                await Task.Delay(250, token);           // токен передан и в задержку
            }
            return $"Задача {id}: завершена ({totalMs} мс)";
        }
        catch (OperationCanceledException)
        {
            return $"Задача {id}: отменена";
        }
    }

    static async Task Main()
    {
        Console.WriteLine("=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 5: пул задач с отменой ===\n");

        int[] durations = { 500, 1000, 1500, 2500, 3000, 4000 };
        CancellationTokenSource cts = new CancellationTokenSource();
        cts.CancelAfter(2000);                          // общая отмена через 2 секунды
        Console.WriteLine($"Запущено {durations.Length} задач, отмена через 2000 мс\n");

        Stopwatch sw = Stopwatch.StartNew();
        List<Task<string>> tasks = new List<Task<string>>();
        for (int i = 0; i < durations.Length; i++)
        {
            Console.WriteLine($"  Задача {i + 1}: ожидает запуска ({durations[i]} мс)");
            tasks.Add(WorkAsync(i + 1, durations[i], cts.Token));
        }

        string[] results = await Task.WhenAll(tasks);   // задачи сами ловят отмену
        sw.Stop();

        Console.WriteLine();
        foreach (string line in results) Console.WriteLine(line);

        int completed = results.Count(r => r.Contains("завершена"));
        Console.WriteLine($"\nЗавершено успешно: {completed}");
        Console.WriteLine($"Отменено: {results.Length - completed}");
        Console.WriteLine($"Общее время: {sw.ElapsedMilliseconds} мс");
        cts.Dispose();
    }
}
""")
label("Ожидаемый результат выполнения:")
out(r"""
=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 5: пул задач с отменой ===

Запущено 6 задач, отмена через 2000 мс

  Задача 1: ожидает запуска (500 мс)
  Задача 2: ожидает запуска (1000 мс)
  Задача 3: ожидает запуска (1500 мс)
  Задача 4: ожидает запуска (2500 мс)
  Задача 5: ожидает запуска (3000 мс)
  Задача 6: ожидает запуска (4000 мс)

Задача 1: завершена (500 мс)
Задача 2: завершена (1000 мс)
Задача 3: завершена (1500 мс)
Задача 4: отменена
Задача 5: отменена
Задача 6: отменена

Завершено успешно: 3
Отменено: 3
Общее время: 2013 мс
""")
lead("Пояснение: ",
     "Один CancellationTokenSource управляет всей группой: CancelAfter(2000) запускает таймер, который "
     "через две секунды подаёт сигнал отмены всем задачам сразу. Задачи с длительностью 500, 1000 и "
     "1500 мс успевают закончиться, остальные три получают OperationCanceledException — либо из "
     "ThrowIfCancellationRequested, либо из Task.Delay(250, token), который тоже умеет отменяться. "
     "Каждая задача перехватывает исключение сама и возвращает строку-статус, поэтому Task.WhenAll "
     "не выбрасывает исключение и отчёт печатается полностью. Общее время — около 2000 мс, то есть "
     "время до отмены, а не 4000 мс самой长 длительной задачи. CancellationTokenSource реализует "
     "IDisposable, поэтому в конце вызывается Dispose.")

h(2, "Вопросы для самоконтроля")
qa(1, "Что такое асинхронное программирование? Для чего оно используется?",
   "Это подход, при котором длительные операции выполняются без блокировки текущего потока: поток "
   "освобождается на время ожидания и занимается другой работой, а после завершения операции метод "
   "продолжается с того же места. Применяется для операций ввода-вывода (файлы, сеть, БД) и для "
   "сохранения отзывчивости интерфейса, а также для одновременного запуска множества ожидающих операций.")
qa(2, "Чем отличается асинхронность от многопоточности?",
   "Многопоточность распараллеливает вычисления по ядрам и создаёт (или занимает) потоки — она нужна "
   "для CPU-нагрузки. Асинхронность не создаёт потоков для операций ожидания: пока идёт ввод-вывод или "
   "задержка, поток свободен. Накладные расходы асинхронности меньше, а синхронизация проще, так как "
   "код между двумя await выполняется последовательно.")
qa(3, "Что такое ключевые слова async и await? Как они работают?",
   "async — модификатор метода: компилятор превращает метод в конечный автомат, способный "
   "приостанавливаться и возобновляться. await применяется к задаче: если задача ещё не завершена, "
   "метод возвращает управление вызывающему коду, не блокируя поток; после завершения задачи "
   "выполнение продолжается со следующей строки, возможно уже на другом потоке пула.")
qa(4, "Какие типы могут возвращать асинхронные методы?",
   "Task — для операции без результата, Task<T> — с результатом, void — только для обработчиков "
   "событий (его нельзя дождаться и нельзя поймать его исключения). Также можно возвращать "
   "ValueTask/ValueTask<T> для снижения аллокаций и IAsyncEnumerable<T> для асинхронного потока "
   "элементов, потребляемого через await foreach.")
qa(5, "Что такое Task и Task<T>? Какие у них есть основные методы?",
   "Task представляет асинхронную операцию без результата, Task<T> — операцию со значением типа T. "
   "Основные методы: Task.Run (вычисление в пуле потоков), Task.Delay (асинхронная задержка), "
   "Task.FromResult (готовый результат), Task.WhenAll и Task.WhenAny (комбинаторы), а также Wait и "
   "свойство Result для синхронного ожидания (в асинхронном коде их лучше не использовать).")
qa(6, "Как запустить несколько асинхронных задач параллельно?",
   "Сначала вызвать все асинхронные методы без await и сохранить возвращённые задачи в переменные или "
   "список, а затем один раз дождаться их через await Task.WhenAll(tasks). Если писать await подряд, "
   "операции выполнятся последовательно. Общее время параллельного запуска равно времени самой "
   "длительной задачи.")
qa(7, "Как обрабатывать исключения в асинхронных методах?",
   "Обычным try/catch вокруг await: в отличие от Parallel.For, await распаковывает AggregateException "
   "и пробрасывает исходное исключение, поэтому ловят конкретный тип (например, HttpRequestException "
   "или OperationCanceledException). Исключения async void-методов поймать нельзя — поэтому такие "
   "методы допустимы только для обработчиков событий.")
qa(8, "Что такое Task.WhenAll и Task.WhenAny? Для чего они используются?",
   "WhenAll создаёт задачу, завершающуюся после всех переданных задач; для задач с результатом "
   "возвращает массив результатов в исходном порядке. WhenAny завершается, как только завершится "
   "первая из задач, и возвращает саму эту задачу — используется для таймаутов и выбора самого "
   "быстрого источника. WhenAny не отменяет остальные задачи, их нужно дожидаться или отменять явно.")
qa(9, "Как отменить асинхронную операцию?",
   "Создать CancellationTokenSource, передать его Token в асинхронный метод и в Task.Delay. Внутри "
   "метода периодически вызывать token.ThrowIfCancellationRequested() или проверять "
   "IsCancellationRequested, а снаружи — cts.Cancel() либо cts.CancelAfter(мс). Отмена кооперативная: "
   "задача сама должна отреагировать на сигнал и завершиться, перехватив OperationCanceledException.")
qa(10, "В чем преимущества асинхронного программирования?",
   "Отзывчивый интерфейс (длительные операции не «замораживают» окно), масштабируемость серверов "
   "(поток не простаивает в ожидании ввода-вывода и обслуживает другие запросы), меньше потоков и "
   "переключений контекста, а значит меньше памяти и накладных расходов. Код при этом выглядит "
   "линейным, в отличие от回调-стиля, а ошибки и отмена обрабатываются привычными try/catch и "
   "CancellationToken.")

h(2, "Вывод")
p("В ходе выполнения лабораторной работы были на практике изучены основы асинхронного программирования "
  "в C#: модификатор async и оператор await, асинхронная точка входа async Task Main, различие между "
  "Task.Delay и блокирующим Thread.Sleep, а также смена потока после await в консольном приложении. "
  "На заданиях варианта 5 освоена асинхронная генерация последовательности через IAsyncEnumerable и "
  "await foreach с задержкой между элементами и параллельный запуск двух генераций методом "
  "Task.WhenAll, показавший, что общее время равно времени самой длительной операции, а не сумме "
  "времён. Дополнительно рассмотрены замеры времени отдельных операций классом Stopwatch, ограничение "
  "числа одновременно выполняемых задач семафором SemaphoreSlim и групповая отмена задач через "
  "CancellationTokenSource с обработкой OperationCanceledException. Это позволило понять, чем "
  "асинхронность отличается от многопоточности и почему для процессорной нагрузки внутри асинхронного "
  "метода применяют Task.Run.")

# ======================= СОХРАНЕНИЕ =======================
page_numbers()
BASE = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(BASE, DOC_NAME)
doc.save(path)
print("Готово:", path)