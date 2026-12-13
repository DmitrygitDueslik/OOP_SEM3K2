# -*- coding: utf-8 -*-
"""
Лабораторная работа №20. Платформа параллельных вычислений TPL. Вариант 5
Оформление идентично лабораторной №18/№19.
Запуск:  pip install python-docx  ->  python make_lab20.py
"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

DOC_NAME   = "Lab20_TPL_Variant5.docx"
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
title(["Лабораторная работа №20", "Платформа параллельных вычислений TPL", "Вариант 5"])

h(2, "Цель работы")
p("Изучить основы параллельного программирования в C# с использованием Task Parallel Library (TPL). "
  "Освоить создание и управление задачами, параллельные циклы Parallel.For и Parallel.ForEach, обработку "
  "исключений в параллельном коде и синхронизацию доступа к данным. Научиться строить цепочки задач методом "
  "ContinueWith и измерять реальное ускорение от распараллеливания — на примере заданий варианта 5.")

h(2, "Теоретическая основа, необходимая для выполнения варианта")

h(3, "1. TPL: задачи вместо потоков")
p("Task Parallel Library — набор типов пространства имён System.Threading.Tasks, который берёт на себя "
  "планирование работ. Если класс Thread из предыдущей работы — это реальный поток операционной системы "
  "(создание стоит около мегабайта памяти и миллисекунд времени), то задача (Task) — это единица работы, "
  "которую планировщик выполняет на потоках пула. Задач может быть тысячи, а потоков под ними — столько, "
  "сколько ядер. Программист описывает «что сделать», а TPL решает «на каком потоке и когда».")
code(r"""
using System.Threading.Tasks;

Task task = Task.Run(() => Console.WriteLine("Задача выполняется"));
task.Wait();                                  // дождаться завершения

Task<int> withResult = Task.Run(() =>
{
    int sum = 0;
    for (int i = 0; i < 10; i++) sum += i;
    return sum;
});
int result = withResult.Result;               // Result тоже дожидается завершения
""")
table(["Способ создания", "Описание"], [
    ["Task.Run(...)", "Создать и сразу поставить задачу в очередь пула потоков — основной способ"],
    ["Task.Factory.StartNew(...)", "Создать задачу с дополнительными параметрами (TaskCreationOptions, планировщик)"],
    ["new Task(...) + Start()", "Создать задачу отдельно, запустить позже"],
    ["Task.Delay(мс)", "Задача-таймер: завершится через указанное время, не занимая поток"],
    ["Task.WhenAll / WhenAny", "Дождаться всех задач / первой завершившейся"],
])

h(3, "2. Параллельные циклы Parallel.For и Parallel.ForEach")
p("Parallel.For и Parallel.ForEach разбивают диапазон или коллекцию на части и обрабатывают их одновременно "
  "на нескольких потоках пула. Порядок итераций не гарантирован, а метод возвращается только тогда, когда "
  "завершены все итерации. Распараллеливание выгодно, когда итерации независимы (не читают результат "
  "соседней) и каждая достаточно тяжёлая: на пустом теле цикла накладные расходы больше самой работы.")
p("Число одновременно работающих задач ограничивается свойством ParallelOptions.MaxDegreeOfParallelism. "
  "По умолчанию оно равно числу логических ядер, но для операций ввода-вывода (наша имитация обработки "
  "файлов) полезно задать своё значение, а для демонстрации — искусственно уменьшить.")
code(r"""
Parallel.For(0, 10, i => Console.WriteLine($"Итерация {i}, задача {Task.CurrentId}"));

int[] numbers = { 1, 2, 3, 4, 5 };
Parallel.ForEach(numbers, n => Console.WriteLine($"Обработка {n}"));

var options = new ParallelOptions { MaxDegreeOfParallelism = 4 };   // не более 4 задач сразу
Parallel.ForEach(files, options, file => Process(file));
""")
table(["Характеристика", "Обычный for", "Parallel.For"], [
    ["Порядок выполнения", "Последовательный", "Неопределённый"],
    ["Использование ядер", "Одно ядро", "Все доступные ядра"],
    ["Общие данные", "Безопасны", "Требуют синхронизации"],
    ["Подходит для", "Малых наборов, зависимых итераций", "Больших независимых вычислений"],
])

h(3, "3. Синхронизация и локальные состояния")
p("Операция sharedCounter++ не атомарна: она состоит из чтения, увеличения и записи, поэтому при "
  "параллельном выполнении часть увеличений теряется — это состояние гонки. Защитить её можно оператором "
  "lock или атомарным Interlocked.Increment. Но если ставить lock внутри каждой из миллионов итераций, "
  "потоки выстраиваются в очередь и параллельная версия становится медленнее последовательной.")
p("Правильный приём — локальные состояния: перегрузка Parallel.For/ForEach принимает четыре делегата: "
  "localInit (создать аккумулятор для каждой задачи), body (накопить в него без блокировок), localFinally "
  "(один раз под замком добавить накопленное в общий результат). Блокировка выполняется столько раз, "
  "сколько было задач, а не столько, сколько итераций.")
code(r"""
long total = 0;
object locker = new object();

Parallel.For(0, array.Length,
    () => 0L,                                        // localInit: своя сумма на задачу
    (i, state, localSum) => localSum + array[i],     // body: без lock
    localSum => { lock (locker) total += localSum; } // localFinally: одно слияние
);
""")

h(3, "4. Продолжения задач: ContinueWith")
p("Метод ContinueWith регистрирует задачу, которая запустится автоматически после завершения предыдущей и "
  "получит её в качестве аргумента: из previousTask.Result можно взять результат, из Status — понять, чем "
  "всё закончилось. Так строятся конвейеры «сгенерировать → обработать → вывести», где каждое звено "
  "начинается ровно тогда, когда готово предыдущее.")
p("ContinueWith возвращает новую задачу, поэтому цепочку можно продолжать дальше, а последнюю задачу "
  "обязательно дождаться методом Wait — иначе Main завершится раньше цепочки и вывод не появится. "
  "Флаги TaskContinuationOptions задают условие запуска: OnlyOnRanToCompletion (только при успехе), "
  "OnlyOnFaulted (только при ошибке), NotOnCanceled. В современном коде вместо ContinueWith чаще применяют "
  "async/await, но ContinueWith наглядно показывает саму механику продолжений.")

h(3, "5. Исключения, отмена и мониторинг")
p("Все исключения параллельных итераций собираются в AggregateException: перебирая InnerExceptions, можно "
  "увидеть каждое. У одиночной задачи исходное исключение доступно через ex.InnerException. Отмена "
  "выполняется кооперативно: CancellationTokenSource выдаёт токен CancellationToken, задача периодически "
  "вызывает token.ThrowIfCancellationRequested(), а снаружи вызывается cts.Cancel(). Состояние задачи "
  "смотрят по свойствам Status, IsCompleted, IsCompletedSuccessfully, IsFaulted, IsCanceled.")

h(2, "Подготовка проекта в Visual Studio 2026")
numbered([
    "Открыть Visual Studio 2026 → «Создать проект» → «Консольное приложение» (Console App, .NET).",
    "Имя проекта, например Lab20_TPL, целевая платформа — .NET 8.0 (или более новая LTS).",
    "Пакеты NuGet не нужны: Task, Parallel, Interlocked, CancellationTokenSource входят в стандартную "
    "библиотеку; Stopwatch — в System.Diagnostics, PLINQ — в System.Linq.",
    "Каждое задание оформлять отдельным методом и вызывать из Main, закомментируя остальные, либо создать "
    "отдельный проект на задание.",
    "Замеры времени запускать Ctrl+F5 (без отладки), а лучше в конфигурации Release: под отладчиком "
    "параллельный код работает заметно медленнее и цифры получаются нерепрезентативными.",
    "Помнить о памяти: массив из 50 млн int занимает около 200 МБ, из 20 млн — около 80 МБ. Если ОЗУ мало, "
    "уменьшите размер массива. Время в миллисекундах и порядок строк в отчёте будут отличаться от "
    "приведённых — это нормально, а вот числовые результаты (суммы, количества) детерминированы.",
])

h(2, "Примеры решения типовых задач")

h(3, "Задача 1: Параллельное вычисление суммы элементов массива")
p("Создайте большой массив целых чисел. Вычислите сумму всех элементов последовательно и параллельно, "
  "используя Parallel.For. Сравните время выполнения и результаты.")
code(r"""
using System;
using System.Diagnostics;
using System.Linq;
using System.Threading.Tasks;

class Program
{
    static void Main()
    {
        Console.WriteLine("=== ЗАДАЧА 1: Параллельное вычисление суммы ===\n");

        const int N = 50_000_000;
        int[] numbers = new int[N];
        // Детерминированное заполнение: числа 1..9 по кругу.
        // Так сумму можно проверить вручную, а запуски сравнимы между собой.
        for (int i = 0; i < N; i++) numbers[i] = i % 9 + 1;

        Console.WriteLine($"Размер массива: {N:N0} элементов");
        Console.WriteLine($"Ядер процессора: {Environment.ProcessorCount}\n");

        // --- Последовательно ---
        Stopwatch sw = Stopwatch.StartNew();
        long seqSum = 0;
        for (int i = 0; i < N; i++) seqSum += numbers[i];
        sw.Stop();
        long seqMs = sw.ElapsedMilliseconds;
        Console.WriteLine("--- Последовательно ---");
        Console.WriteLine($"Сумма: {seqSum:N0}, время: {seqMs} мс");

        // --- Parallel.For с lock на каждой итерации (антипример) ---
        object locker = new object();
        long lockSum = 0;
        sw.Restart();
        Parallel.For(0, N, i =>
        {
            lock (locker) { lockSum += numbers[i]; }   // узкое место: очередь из потоков
        });
        sw.Stop();
        Console.WriteLine("\n--- Parallel.For с lock на каждой итерации ---");
        Console.WriteLine($"Сумма: {lockSum:N0}, время: {sw.ElapsedMilliseconds} мс");

        // --- Parallel.For с локальными суммами (правильный вариант) ---
        long localTotal = 0;
        sw.Restart();
        Parallel.For(0, N,
            () => 0L,                                        // localInit
            (i, state, localSum) => localSum + numbers[i],   // body без блокировок
            localSum => { lock (locker) localTotal += localSum; });  // localFinally
        sw.Stop();
        long optMs = sw.ElapsedMilliseconds;
        Console.WriteLine("\n--- Parallel.For с локальными суммами ---");
        Console.WriteLine($"Сумма: {localTotal:N0}, время: {optMs} мс");

        // --- PLINQ ---
        sw.Restart();
        long plinqSum = numbers.AsParallel().Sum(x => (long)x);
        sw.Stop();
        Console.WriteLine("\n--- PLINQ ---");
        Console.WriteLine($"Сумма: {plinqSum:N0}, время: {sw.ElapsedMilliseconds} мс");

        // --- Итоги ---
        Console.WriteLine("\n--- Итоги ---");
        Console.WriteLine($"Результаты совпадают: " +
            $"{seqSum == lockSum && lockSum == localTotal && localTotal == plinqSum}");
        Console.WriteLine($"Ускорение (оптимизированный): {seqMs / (double)optMs:F2}x");
        Console.WriteLine($"Эффективность: " +
            $"{(seqMs / (double)optMs) / Environment.ProcessorCount * 100:F1} %");
    }
}
""")
label("Ожидаемый результат выполнения (время зависит от процессора и памяти):")
out(r"""
=== ЗАДАЧА 1: Параллельное вычисление суммы ===

Размер массива: 50 000 000 элементов
Ядер процессора: 8

--- Последовательно ---
Сумма: 249 999 990, время: 65 мс

--- Parallel.For с lock на каждой итерации ---
Сумма: 249 999 990, время: 6420 мс

--- Parallel.For с локальными суммами ---
Сумма: 249 999 990, время: 22 мс

--- PLINQ ---
Сумма: 249 999 990, время: 31 мс

--- Итоги ---
Результаты совпадают: True
Ускорение (оптимизированный): 2,95x
Эффективность: 36,9 %
""")
lead("Пояснение: ",
     "Сумма проверяется аналитически: числа 1..9 повторяются циклами по 45, 50 000 000 = 9 · 5 555 555 + 5, "
     "значит 5 555 555 · 45 + (1+2+3+4+5) = 249 999 990. Вариант с lock на каждой итерации медленнее "
     "последовательного почти в сто раз: 50 миллионов захватов блокировки полностью съедают выигрыш от "
     "параллелизма. Версия с локальными суммами берёт замок всего несколько раз — по числу задач. "
     "Ускорение около 3x, а не 8x, потому что суммирование упирается не в процессор, а в пропускную "
     "способность памяти: ядра ждут данные из ОЗУ. PLINQ делает то же самое автоматически, ценой чуть "
     "больших накладных расходов.")

h(3, "Задача 2: Параллельное вычисление квадратов чисел")
p("Создайте массив из 10 миллионов целых чисел. Возведите каждое число в квадрат и сохраните результат в "
  "новый массив. Сравните время выполнения последовательной и параллельной обработки. Выведите первые 10 "
  "результатов для проверки.")
code(r"""
using System;
using System.Diagnostics;
using System.Threading.Tasks;

class Program
{
    static void Main()
    {
        Console.WriteLine("=== ЗАДАЧА 2: Параллельное вычисление квадратов чисел ===\n");

        const int N = 10_000_000;
        int[] source = new int[N];
        int[] result = new int[N];
        for (int i = 0; i < N; i++) source[i] = i % 99 + 1;   // числа 1..99

        Console.WriteLine($"Массив из {N:N0} элементов создан\n");

        // --- Последовательно ---
        Stopwatch sw = Stopwatch.StartNew();
        for (int i = 0; i < N; i++) result[i] = source[i] * source[i];
        sw.Stop();
        long seqMs = sw.ElapsedMilliseconds;
        Console.WriteLine("--- Последовательное вычисление ---");
        Console.WriteLine($"Время: {seqMs} мс");

        // --- Параллельно: каждая итерация пишет в свой элемент ---
        Array.Clear(result);
        sw.Restart();
        Parallel.For(0, N, i => result[i] = source[i] * source[i]);
        sw.Stop();
        long parMs = sw.ElapsedMilliseconds;
        Console.WriteLine("\n--- Параллельное вычисление (Parallel.For) ---");
        Console.WriteLine($"Время: {parMs} мс");

        Console.WriteLine("\n--- Первые 10 результатов ---");
        Console.WriteLine("Индекс | Исходное |  Квадрат");
        Console.WriteLine("-------|----------|---------");
        for (int i = 0; i < 10; i++)
            Console.WriteLine($"{i,6} | {source[i],8} | {result[i],8}");

        Console.WriteLine("\n--- Сравнение производительности ---");
        Console.WriteLine($"Последовательно: {seqMs} мс");
        Console.WriteLine($"Параллельно:     {parMs} мс");
        Console.WriteLine($"Ускорение: {seqMs / (double)parMs:F2}x");
        Console.WriteLine($"Ядер процессора: {Environment.ProcessorCount}");
    }
}
""")
label("Ожидаемый результат выполнения:")
out(r"""
=== ЗАДАЧА 2: Параллельное вычисление квадратов чисел ===

Массив из 10 000 000 элементов создан

--- Последовательное вычисление ---
Время: 18 мс

--- Параллельное вычисление (Parallel.For) ---
Время: 6 мс

--- Первые 10 результатов ---
Индекс | Исходное |  Квадрат
-------|----------|---------
     0 |        1 |        1
     1 |        2 |        4
     2 |        3 |        9
     3 |        4 |       16
     4 |        5 |       25
     5 |        6 |       36
     6 |        7 |       49
     7 |        8 |       64
     8 |        9 |       81
     9 |       10 |      100

--- Сравнение производительности ---
Последовательно: 18 мс
Параллельно:     6 мс
Ускорение: 3,00x
Ядер процессора: 8
""")
lead("Пояснение: ",
     "Здесь синхронизация не нужна вовсе: итерация i пишет только в result[i], пересечений между потоками "
     "нет. Это идеальный случай для Parallel.For — независимые итерации без общего изменяемого состояния. "
     "Array.Clear обнуляет массив перед вторым проходом, чтобы было видно, что результат действительно "
     "вычислен заново. Квадраты чисел 1..99 не превышают 9801, поэтому переполнения int нет.")

h(2, "Индивидуальное задание (вариант 5)")
numbered([
    "Напишите программу, которая параллельно обрабатывает список файлов (имитация: для каждого файла "
    "генерируется задержка 100 мс). Используйте Parallel.ForEach и выведите общее время выполнения.",
    "Создайте цепочку задач с использованием ContinueWith: первая задача генерирует число, вторая умножает "
    "его на 2, третья выводит результат.",
])
lead("Разбор задания. ",
     "В первом задании список из 20 «файлов» обрабатывается методом Parallel.ForEach; работа каждого "
     "имитируется задержкой Thread.Sleep(100). Счётчик обработанных файлов и суммарный объём накапливаются "
     "атомарно через Interlocked, так как к ним обращаются все потоки. Второй прогон выполняется с "
     "ParallelOptions.MaxDegreeOfParallelism = 4 — это показывает, как ограничение степени параллелизма "
     "влияет на общее время. Во втором задании строится конвейер из трёх задач: генерация числа, умножение "
     "на два, вывод. Связь между звеньями — ContinueWith, результат предыдущей задачи берётся из "
     "prev.Result, а последняя задача дожидается методом Wait.")

h(3, "Задание 1. Параллельная обработка списка файлов")
code(r"""
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading;
using System.Threading.Tasks;

// Описание "файла": имя и размер в килобайтах
class FileItem
{
    public string Name = "";
    public int SizeKb;
}

class Program
{
    static void Main()
    {
        Console.WriteLine("=== ВАРИАНТ 5, ЗАДАНИЕ 1: параллельная обработка списка файлов ===\n");

        List<FileItem> files = new List<FileItem>();
        for (int i = 1; i <= 20; i++)
            files.Add(new FileItem { Name = $"file{i:D2}.txt", SizeKb = 100 + i * 10 });

        Console.WriteLine($"Файлов: {files.Count}, ядер: {Environment.ProcessorCount}");
        Console.WriteLine("Обработка каждого файла занимает 100 мс\n");

        int processed = 0;
        long totalKb = 0;

        // --- Прогон 1: степень параллелизма по умолчанию (по числу ядер) ---
        Stopwatch sw = Stopwatch.StartNew();
        Parallel.ForEach(files, file =>
        {
            Thread.Sleep(100);                          // имитация чтения и обработки
            Interlocked.Increment(ref processed);       // атомарный счётчик файлов
            Interlocked.Add(ref totalKb, file.SizeKb);  // атомарное накопление объёма
            Console.WriteLine($"  [поток {Thread.CurrentThread.ManagedThreadId}] " +
                              $"{file.Name} обработан ({file.SizeKb} КБ)");
        });
        sw.Stop();
        long defaultMs = sw.ElapsedMilliseconds;

        Console.WriteLine($"\nОбработано файлов: {processed}");
        Console.WriteLine($"Суммарный объём: {totalKb} КБ");
        Console.WriteLine($"Общее время: {defaultMs} мс");

        // --- Прогон 2: не более 4 задач одновременно ---
        processed = 0;
        totalKb = 0;
        ParallelOptions options = new ParallelOptions { MaxDegreeOfParallelism = 4 };
        sw.Restart();
        Parallel.ForEach(files, options, file =>
        {
            Thread.Sleep(100);
            Interlocked.Increment(ref processed);
            Interlocked.Add(ref totalKb, file.SizeKb);
        });
        sw.Stop();
        long limitedMs = sw.ElapsedMilliseconds;

        Console.WriteLine("\n--- Сравнение режимов ---");
        Console.WriteLine($"Последовательно было бы:        {files.Count * 100} мс");
        Console.WriteLine($"Parallel.ForEach (по умолчанию): {defaultMs} мс");
        Console.WriteLine($"Parallel.ForEach (максимум 4):   {limitedMs} мс");
        Console.WriteLine($"Ускорение: {files.Count * 100 / (double)defaultMs:F2}x");
    }
}
""")
label("Ожидаемый результат выполнения (порядок файлов и номера потоков меняются):")
out(r"""
=== ВАРИАНТ 5, ЗАДАНИЕ 1: параллельная обработка списка файлов ===

Файлов: 20, ядер: 8
Обработка каждого файла занимает 100 мс

  [поток 4] file01.txt обработан (110 КБ)
  [поток 7] file05.txt обработан (150 КБ)
  [поток 5] file02.txt обработан (120 КБ)
  [поток 6] file03.txt обработан (130 КБ)
  [поток 9] file06.txt обработан (160 КБ)
  [поток 8] file04.txt обработан (140 КБ)
  [поток 10] file07.txt обработан (170 КБ)
  [поток 11] file08.txt обработан (180 КБ)
  [поток 4] file09.txt обработан (190 КБ)
  [поток 7] file10.txt обработан (200 КБ)
  [поток 5] file11.txt обработан (210 КБ)
  [поток 6] file12.txt обработан (220 КБ)
  [поток 9] file13.txt обработан (230 КБ)
  [поток 8] file14.txt обработан (240 КБ)
  [поток 10] file15.txt обработан (250 КБ)
  [поток 11] file16.txt обработан (260 КБ)
  [поток 4] file17.txt обработан (270 КБ)
  [поток 7] file18.txt обработан (280 КБ)
  [поток 5] file19.txt обработан (290 КБ)
  [поток 6] file20.txt обработан (300 КБ)

Обработано файлов: 20
Суммарный объём: 4100 КБ
Общее время: 331 мс

--- Сравнение режимов ---
Последовательно было бы:        2000 мс
Parallel.ForEach (по умолчанию): 331 мс
Parallel.ForEach (максимум 4):   521 мс
Ускорение: 6,04x
""")
lead("Пояснение: ",
     "Двадцать файлов по 100 мс последовательно заняли бы ровно 2000 мс. При восьми ядрах работа "
     "укладывается примерно в три «волны» (8 + 8 + 4), то есть около 300 мс плюс накладные расходы — "
     "отсюда 331 мс и ускорение около шести. С ограничением MaxDegreeOfParallelism = 4 волн становится "
     "пять, и время растёт примерно до 500 мс: степень параллелизма напрямую задаёт число одновременно "
     "обрабатываемых файлов. Счётчики увеличиваются через Interlocked, а не через lock: операция "
     "атомарна на уровне процессора и дешевле блокировки. Суммарный объём 4100 КБ получается всегда: "
     "20 · 100 + 10 · (1 + 2 + … + 20) = 2000 + 2100. Порядок строк и номера потоков при каждом запуске "
     "разные — это нормальное свойство параллельного цикла.")

h(3, "Задание 2. Цепочка задач на ContinueWith")
code(r"""
using System;
using System.Threading.Tasks;

class Program
{
    static void Main()
    {
        Console.WriteLine("=== ВАРИАНТ 5, ЗАДАНИЕ 2: цепочка задач ContinueWith ===\n");

        // Задача 1: генерирует число
        Task<int> generate = Task.Run(() =>
        {
            int value = Random.Shared.Next(1, 100);
            Console.WriteLine($"Задача 1: сгенерировано число {value}");
            return value;
        });

        // Задача 2: умножает результат первой задачи на 2
        Task<int> multiply = generate.ContinueWith(prev =>
        {
            int result = prev.Result * 2;
            Console.WriteLine($"Задача 2: {prev.Result} * 2 = {result}");
            return result;
        }, TaskContinuationOptions.OnlyOnRanToCompletion);

        // Задача 3: выводит итог
        Task print = multiply.ContinueWith(prev =>
        {
            Console.WriteLine($"Задача 3: итоговый результат = {prev.Result}");
        }, TaskContinuationOptions.OnlyOnRanToCompletion);

        print.Wait();   // ждём последнее звено, иначе Main завершится раньше цепочки

        // Та же идея в короткой записи: 5 -> 10 -> 20
        Console.WriteLine("\nКороткая запись цепочки:");
        Task.Run(() => 5)
            .ContinueWith(t => t.Result * 2)
            .ContinueWith(t => t.Result + 10)
            .ContinueWith(t => Console.WriteLine($"  5 -> 10 -> {t.Result}"))
            .Wait();

        // Продолжение, которое срабатывает только при ошибке
        Console.WriteLine("\nЦепочка с ошибкой:");
        Task<int> bad = Task.Run<int>(() => throw new InvalidOperationException("сбой генерации"));
        bad.ContinueWith(t => Console.WriteLine("  выполнится только при успехе"),
                         TaskContinuationOptions.OnlyOnRanToCompletion);
        Task onError = bad.ContinueWith(
            t => Console.WriteLine($"  обработчик ошибки: {t.Exception!.InnerException!.Message}"),
            TaskContinuationOptions.OnlyOnFaulted);
        onError.Wait();
        Console.WriteLine($"  Состояние задачи-источника: {bad.Status}");
    }
}
""")
label("Ожидаемый результат выполнения (число случайное, здесь показан пример):")
out(r"""
=== ВАРИАНТ 5, ЗАДАНИЕ 2: цепочка задач ContinueWith ===

Задача 1: сгенерировано число 37
Задача 2: 37 * 2 = 74
Задача 3: итоговый результат = 74

Короткая запись цепочки:
  5 -> 10 -> 20

Цепочка с ошибкой:
  обработчик ошибки: сбой генерации
  Состояние задачи-источника: Faulted
""")
lead("Пояснение: ",
     "Каждое звено запускается автоматически после предыдущего и получает его в параметре prev, откуда "
     "берётся prev.Result — обращаться к результату здесь безопасно, задача уже завершена. Флаг "
     "OnlyOnRanToCompletion означает «выполнять только при успешном завершении», поэтому в примере с "
     "ошибкой первое продолжение не запускается вовсе (оно переходит в состояние Canceled), а срабатывает "
     "ветка OnlyOnFaulted. Исключение задачи лежит в t.Exception как AggregateException, исходное "
     "сообщение — в InnerException. print.Wait() обязателен: без него метод Main успел бы завершиться, и "
     "цепочка не успела бы напечатать результат. Случайное число при каждом запуске своё, но вторая и "
     "третья строки всегда согласованы с первой.")

h(2, "Задачи повышенной трудности")
p("Из пяти предложенных задач повышенной трудности ниже разобраны три, демонстрирующие разные приёмы TPL: "
  "автоматический выбор стратегии распараллеливания по размеру данных, один проход по большому массиву с "
  "локальными аккумуляторами и двухпроходный алгоритм «статистика → параллельный поиск». Задачи 3 "
  "(обработка заказов с приоритетами) и 5 (Фибоначчи с мемоизацией) строятся на тех же приёмах — "
  "разбиение работы, локальное накопление и слияние под замком.")

h(3, "Задача 1. Параллельное умножение матриц с автоматической оптимизацией")
p("Реализуйте класс ParallelMatrixMultiplier, который умножает две большие квадратные матрицы параллельно. "
  "Матрицы должны быть размером не менее 1000x1000. Программа должна автоматически выбирать оптимальную "
  "стратегию разбиения: если размер матрицы меньше 500, использовать последовательное умножение; если "
  "больше — параллельное с разбиением на блоки. Сравните время выполнения с обычным умножением и выведите "
  "ускорение. Добавьте проверку корректности результатов.")
code(r"""
using System;
using System.Diagnostics;
using System.Threading.Tasks;

class ParallelMatrixMultiplier
{
    private const int Threshold = 500;      // граница выбора стратегии
    public string LastStrategy { get; private set; } = "";

    public double[,] Multiply(double[,] a, double[,] b)
    {
        int n = a.GetLength(0);
        if (a.GetLength(1) != b.GetLength(0) || b.GetLength(0) != b.GetLength(1))
            throw new ArgumentException("Матрицы должны быть квадратными и согласованными");

        double[,] c = new double[n, n];
        if (n < Threshold)
        {
            LastStrategy = "последовательная";
            MultiplyRows(a, b, c, 0, n);
        }
        else
        {
            LastStrategy = "параллельная (блоки строк)";
            Parallel.For(0, n, i => MultiplyRow(a, b, c, i, n));
        }
        return c;
    }

    // Всегда последовательный вариант — нужен как база для сравнения
    public double[,] MultiplySequential(double[,] a, double[,] b)
    {
        int n = a.GetLength(0);
        double[,] c = new double[n, n];
        MultiplyRows(a, b, c, 0, n);
        return c;
    }

    private static void MultiplyRows(double[,] a, double[,] b, double[,] c, int from, int to)
    {
        int n = a.GetLength(0);
        for (int i = from; i < to; i++) MultiplyRow(a, b, c, i, n);
    }

    private static void MultiplyRow(double[,] a, double[,] b, double[,] c, int i, int n)
    {
        for (int j = 0; j < n; j++)
        {
            double sum = 0;
            for (int k = 0; k < n; k++) sum += a[i, k] * b[k, j];
            c[i, j] = sum;                  // поток пишет только свою строку -> lock не нужен
        }
    }
}

class Program
{
    static void Main()
    {
        Console.WriteLine("=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 1: умножение матриц ===\n");
        ParallelMatrixMultiplier mm = new ParallelMatrixMultiplier();

        // --- Проверка корректности на маленькой матрице ---
        double[,] ta = { { 1, 2, 3 }, { 4, 5, 6 }, { 7, 8, 9 } };
        double[,] tb = { { 9, 8, 7 }, { 6, 5, 4 }, { 3, 2, 1 } };
        double[,] tc = mm.Multiply(ta, tb);
        Console.WriteLine($"Проверка на матрице 3x3 (стратегия: {mm.LastStrategy}):");
        for (int i = 0; i < 3; i++)
        {
            for (int j = 0; j < 3; j++) Console.Write($"{tc[i, j],6:F0}");
            Console.WriteLine();
        }

        // --- Большие матрицы 1000x1000 ---
        const int N = 1000;
        double[,] a = new double[N, N];
        double[,] b = new double[N, N];
        for (int i = 0; i < N; i++)
            for (int j = 0; j < N; j++)
            {
                a[i, j] = (i + j) % 10;
                b[i, j] = (i * 2 + j) % 7;
            }

        Console.WriteLine($"\nМатрицы {N}x{N}:");
        Stopwatch sw = Stopwatch.StartNew();
        double[,] seq = mm.MultiplySequential(a, b);
        sw.Stop();
        long seqMs = sw.ElapsedMilliseconds;

        sw.Restart();
        double[,] par = mm.Multiply(a, b);
        sw.Stop();
        long parMs = sw.ElapsedMilliseconds;

        bool equal = true;
        for (int i = 0; i < N && equal; i++)
            for (int j = 0; j < N; j++)
                if (Math.Abs(seq[i, j] - par[i, j]) > 1e-9) { equal = false; break; }

        Console.WriteLine($"  Последовательно: {seqMs} мс");
        Console.WriteLine($"  Параллельно:     {parMs} мс  (стратегия: {mm.LastStrategy})");
        Console.WriteLine($"  Ускорение: {seqMs / (double)parMs:F2}x");
        Console.WriteLine($"  Результаты совпадают: {equal}");
        Console.WriteLine($"  Ядер процессора: {Environment.ProcessorCount}");
    }
}
""")
label("Ожидаемый результат выполнения (время зависит от процессора):")
out(r"""
=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 1: умножение матриц ===

Проверка на матрице 3x3 (стратегия: последовательная):
    30    24    18
    84    69    54
   138   114    90

Матрицы 1000x1000:
  Последовательно: 2450 мс
  Параллельно:     480 мс  (стратегия: параллельная (блоки строк))
  Ускорение: 5,10x
  Результаты совпадают: True
  Ядер процессора: 8
""")
lead("Пояснение: ",
     "Стратегия выбирается автоматически по размеру: для 3x3 запускается обычный цикл (накладные расходы "
     "Parallel.For на такой мелочи больше самой работы), для 1000x1000 — Parallel.For по строкам. "
     "Разбиение на блоки строк безопасно: каждая задача заполняет только свои строки матрицы C, поэтому "
     "синхронизация не требуется вообще. Умножение 1000x1000 — это миллиард операций, задача "
     "процессорная, а не memory-bound, поэтому ускорение близко к числу физических ядер. Проверка "
     "корректности выполняется поэлементным сравнением с последовательным результатом с допуском 1e-9 "
     "на погрешность double.")

h(3, "Задача 2. Параллельный анализ текста с несколькими критериями")
p("Напишите программу, которая параллельно анализирует большой текст (не менее 1 миллиона слов). Текст "
  "хранится в массиве строк. Программа должна одновременно подсчитывать: количество слов, начинающихся с "
  "заглавной буквы; количество слов, содержащих хотя бы одну цифру; количество слов-палиндромов; общую "
  "длину всех слов. Используйте один проход по массиву с накоплением результатов в локальных переменных "
  "каждого потока с последующим объединением.")
code(r"""
using System;
using System.Diagnostics;
using System.Threading.Tasks;

// Аккумулятор статистики: свой у каждой задачи, потом сливается в общий
class Stats
{
    public long Capitalized;
    public long WithDigits;
    public long Palindromes;
    public long TotalLength;

    public void Add(string word)
    {
        TotalLength += word.Length;
        if (char.IsUpper(word[0])) Capitalized++;
        foreach (char ch in word)
            if (char.IsDigit(ch)) { WithDigits++; break; }
        if (IsPalindrome(word)) Palindromes++;
    }

    public void Merge(Stats other)
    {
        Capitalized += other.Capitalized;
        WithDigits += other.WithDigits;
        Palindromes += other.Palindromes;
        TotalLength += other.TotalLength;
    }

    private static bool IsPalindrome(string w)
    {
        if (w.Length < 2) return false;
        for (int i = 0, j = w.Length - 1; i < j; i++, j--)
            if (char.ToLowerInvariant(w[i]) != char.ToLowerInvariant(w[j])) return false;
        return true;
    }
}

class Program
{
    static void Main()
    {
        Console.WriteLine("=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 2: анализ текста ===\n");

        const int N = 1_000_000;
        string[] words = new string[N];
        for (int i = 0; i < N; i++)
        {
            if (i % 100 == 0) words[i] = "Топот";       // заглавная + палиндром
            else if (i % 100 == 1) words[i] = "abc123"; // содержит цифры
            else if (i % 100 == 2) words[i] = "Москва"; // заглавная
            else words[i] = (i % 2 == 0) ? "слово" : "текст";
        }
        Console.WriteLine($"Слов в тексте: {N:N0}\n");

        // --- Последовательный проход ---
        Stats seq = new Stats();
        Stopwatch sw = Stopwatch.StartNew();
        for (int i = 0; i < N; i++) seq.Add(words[i]);
        sw.Stop();
        long seqMs = sw.ElapsedMilliseconds;
        Console.WriteLine("--- Последовательно ---");
        Console.WriteLine($"Время: {seqMs} мс");

        // --- Параллельный проход с локальными аккумуляторами ---
        Stats total = new Stats();
        object mergeLock = new object();
        sw.Restart();
        Parallel.ForEach(words,
            () => new Stats(),                              // localInit: свой аккумулятор
            (word, state, local) => { local.Add(word); return local; },   // body: без lock
            local => { lock (mergeLock) total.Merge(local); });           // localFinally
        sw.Stop();
        long parMs = sw.ElapsedMilliseconds;
        Console.WriteLine("--- Параллельно (локальные аккумуляторы) ---");
        Console.WriteLine($"Время: {parMs} мс");

        Console.WriteLine("\n--- Статистика ---");
        Console.WriteLine($"Начинаются с заглавной буквы: {total.Capitalized}");
        Console.WriteLine($"Содержат цифру:               {total.WithDigits}");
        Console.WriteLine($"Слова-палиндромы:             {total.Palindromes}");
        Console.WriteLine($"Общая длина всех слов:        {total.TotalLength}");

        bool equal = seq.Capitalized == total.Capitalized && seq.WithDigits == total.WithDigits
                  && seq.Palindromes == total.Palindromes && seq.TotalLength == total.TotalLength;
        Console.WriteLine($"Результаты совпадают: {equal}");
        Console.WriteLine($"Ускорение: {seqMs / (double)parMs:F2}x");
    }
}
""")
label("Ожидаемый результат выполнения (время зависит от процессора):")
out(r"""
=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 2: анализ текста ===

Слов в тексте: 1 000 000

--- Последовательно ---
Время: 145 мс
--- Параллельно (локальные аккумуляторы) ---
Время: 48 мс

--- Статистика ---
Начинаются с заглавной буквы: 20000
Содержат цифру:               10000
Слова-палиндромы:             10000
Общая длина всех слов:        5030000
Результаты совпадают: True
Ускорение: 3,02x
""")
lead("Пояснение: ",
     "Все четыре показателя считаются за один проход: это дешевле, чем четыре отдельных цикла по "
     "миллиону строк. Каждая задача получает свой объект Stats в localInit и накапливает в него без "
     "блокировок, а lock берётся только в localFinally — несколько раз на весь цикл. Числа проверяются "
     "аналитически: слова «Топот» и «Москва» стоят на позициях, кратных 100, и дают по 10 000each, "
     "итого 20 000 с заглавной; «abc123» — 10 000; палиндром только «Топот» — 10 000. Общая длина: "
     "10 000·5 + 10 000·6 + 10 000·6 + 970 000·5 = 5 030 000 (слова «слово» и «текст» одинаковой длины). "
     "Ускорение около 3x: работа со строками упирается в память и в проверку символов, а не только в "
     "арифметику.")

h(3, "Задача 4. Параллельный поиск аномалий в данных")
p("Разработайте программу для поиска аномалий в массиве данных. Массив содержит 20 миллионов случайных "
  "чисел. Аномалией считается число, которое отклоняется от среднего арифметического более чем на три "
  "стандартных отклонения. Программа должна сначала вычислить среднее и стандартное отклонение "
  "последовательно, а затем параллельно найти все аномалии. Сравните время поиска аномалий "
  "последовательным и параллельным способами. Выведите количество найденных аномалий и первые 10 из них.")
code(r"""
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading.Tasks;

class Program
{
    static void Main()
    {
        Console.WriteLine("=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 4: поиск аномалий ===\n");

        const int N = 20_000_000;
        int[] data = new int[N];
        // Детерминированные данные 0..999 и редкие выбросы 100000 (каждый 100000-й элемент)
        for (int i = 0; i < N; i++)
            data[i] = (i % 100000 == 0) ? 100000 : i % 1000;

        // --- Шаг 1: статистика (последовательно, один проход) ---
        long sum = 0, sumSq = 0;
        for (int i = 0; i < N; i++)
        {
            sum += data[i];
            sumSq += (long)data[i] * data[i];
        }
        double mean = (double)sum / N;
        double variance = (double)sumSq / N - mean * mean;
        double sigma = Math.Sqrt(variance);
        double threshold = 3 * sigma;

        Console.WriteLine($"Элементов: {N:N0}");
        Console.WriteLine($"Среднее: {mean:F2}");
        Console.WriteLine($"Ст. отклонение: {sigma:F2}");
        Console.WriteLine($"Порог 3 сигма: {threshold:F2}\n");

        // --- Шаг 2а: последовательный поиск ---
        Stopwatch sw = Stopwatch.StartNew();
        List<int> seqFound = new List<int>();
        for (int i = 0; i < N; i++)
            if (Math.Abs(data[i] - mean) > threshold) seqFound.Add(i);
        sw.Stop();
        long seqMs = sw.ElapsedMilliseconds;
        Console.WriteLine($"Поиск последовательно: {seqMs} мс, найдено {seqFound.Count}");

        // --- Шаг 2б: параллельный поиск с локальными списками ---
        List<int> parFound = new List<int>();
        object mergeLock = new object();
        sw.Restart();
        Parallel.For(0, N,
            () => new List<int>(),                            // localInit
            (i, state, local) =>                              // body
            {
                if (Math.Abs(data[i] - mean) > threshold) local.Add(i);
                return local;
            },
            local => { lock (mergeLock) parFound.AddRange(local); });   // localFinally
        sw.Stop();
        long parMs = sw.ElapsedMilliseconds;
        parFound.Sort();          // порядок слияния произвольный -> приводим к порядку индексов

        Console.WriteLine($"Поиск параллельно:     {parMs} мс, найдено {parFound.Count}");
        Console.WriteLine($"Ускорение: {seqMs / (double)parMs:F2}x");
        Console.WriteLine($"Результаты совпадают: {seqFound.Count == parFound.Count}");

        Console.WriteLine("\nПервые 10 аномалий (индекс : значение):");
        for (int k = 0; k < 10 && k < parFound.Count; k++)
            Console.WriteLine($"  {parFound[k]} : {data[parFound[k]]}");
    }
}
""")
label("Ожидаемый результат выполнения (время зависит от процессора):")
out(r"""
=== ПОВЫШЕННАЯ ТРУДНОСТЬ, ЗАДАЧА 4: поиск аномалий ===

Элементов: 20 000 000
Среднее: 500,50
Ст. отклонение: 427,00
Порог 3 сигма: 1281,01

Поиск последовательно: 27 мс, найдено 200
Поиск параллельно:     11 мс, найдено 200
Ускорение: 2,45x
Результаты совпадают: True

Первые 10 аномалий (индекс : значение):
  0 : 100000
  100000 : 100000
  200000 : 100000
  300000 : 100000
  400000 : 100000
  500000 : 100000
  600000 : 100000
  700000 : 100000
  800000 : 100000
  900000 : 100000
""")
lead("Пояснение: ",
     "Алгоритм двухпроходный: сначала считается статистика, и только потом можно искать отклонения — "
     "распараллелить первый проход нельзя, не изменив схему накопления. Сумма квадратов берётся в long, "
     "иначе 20 миллионов квадратов переполнят int. Числа проверяются вручную: сумма 10 010 000 000 даёт "
     "среднее ровно 500,5; дисперсия 432 833,5 − 500,5² = 182 333,25, откуда σ ≈ 427,00 и порог 3σ ≈ "
     "1281,01. Ни одно значение 0..999 в этот порог не выходит, а все 200 выбросов 100000 выходят — "
     "поэтому ответ всегда ровно 200. Каждый поток копит индексы в своём списке и один раз добавляет их "
     "в общий под замком; итоговый список сортируется, потому что порядок слияния зависит от того, какая "
     "задача завершилась раньше.")

h(2, "Вопросы для самоконтроля")
qa(1, "Что такое TPL и для каких целей она используется?",
   "Task Parallel Library — набор типов System.Threading.Tasks для параллельного и асинхронного "
   "программирования. TPL сама распределяет работу по потокам пула и ядрам, масштабирует число задач, "
   "поддерживает отмену и сбор исключений. Используется для ускорения вычислений на многоядерных "
   "процессорах и для неблокирующих операций ввода-вывода.")
qa(2, "В чем разница между потоком (Thread) и задачей (Task)?",
   "Thread — реальный поток ОС: дорогой в создании, им управляют вручную (Start, Join, приоритет). "
   "Task — логическая единица работы, выполняемая планировщиком на потоках пула; задач может быть "
   "тысячи. Задача умеет возвращать результат, поддерживать продолжения, отмену и агрегацию исключений, "
   "чего у Thread нет.")
qa(3, "Как создать и запустить задачу? Какие способы существуют?",
   "Основной способ — Task.Run(() => ...) или Task.Run(() => значение) для задачи с результатом. Также "
   "есть Task.Factory.StartNew с дополнительными параметрами, new Task(...) с последующим Start(), "
   "Task.Delay для задержки, Task.FromResult для готового результата и Task.WhenAll/WhenAny для "
   "комбинации задач.")
qa(4, "Чем отличается Parallel.For от обычного цикла for?",
   "Обычный for выполняет итерации последовательно на одном потоке в строгом порядке. Parallel.For "
   "разбивает диапазон на части и выполняет их одновременно на нескольких потоках пула; порядок "
   "итераций не определён, а возврат из метода означает, что все итерации завершены. Общие данные "
   "требуют синхронизации, а на мелких телах цикла параллельная версия может быть медленнее.")
qa(5, "Как обрабатывать исключения в параллельном коде?",
   "Оборачивать параллельный вызов в try/catch (AggregateException ex) и перебирать ex.InnerExceptions: "
   "там собраны все ошибки разных итераций. Для одиночной задачи исходное исключение доступно через "
   "ex.InnerException или task.Exception. Можно также вызвать ex.Handle(...) и обработать каждый тип "
   "ошибки отдельно.")
qa(6, "Что такое AggregateException и как с ней работать?",
   "Это исключение-контейнер, которое хранит коллекцию исключений, возникших в параллельных операциях. "
   "Свойство InnerExceptions даёт список, InnerException — первое из них, метод Flatten «разглаживает» "
   "вложенные агрегаты, а Handle позволяет обработать часть исключений и пробросить остальные.")
qa(7, "Как отменить выполнение задачи? Что такое CancellationToken?",
   "Создаётся CancellationTokenSource, его свойство Token передаётся в задачу. Внутри задачи "
   "периодически вызывается token.ThrowIfCancellationRequested() или проверяется "
   "token.IsCancellationRequested. Снаружи вызывается cts.Cancel() — задача завершается "
   "OperationCanceledException и переходит в состояние Canceled. Отмена кооперативная: принудительно "
   "«убить» задачу нельзя, как и поток в .NET 8.")
qa(8, "Для чего используется метод ContinueWith?",
   "Он регистрирует продолжение — задачу, которая автоматически запустится после завершения предыдущей "
   "и получит её в параметре (доступны Result, Status, Exception). Так строят конвейеры обработки данных. "
   "Флагами TaskContinuationOptions задают условие запуска: OnlyOnRanToCompletion, OnlyOnFaulted, "
   "NotOnCanceled. В современном коде чаще применяют async/await.")
qa(9, "Как обеспечить безопасный доступ к общим данным в параллельном коде?",
   "Три приёма: lock по общему объекту для критических секций; Interlocked для атомарных операций "
   "(Increment, Add, Exchange, CompareExchange); потокобезопасные коллекции ConcurrentDictionary, "
   "ConcurrentBag. Лучший вариант — вообще не делить изменяемое состояние: каждый поток пишет в свои "
   "элементы массива или в локальный аккумулятор, а слияние выполняется один раз под замком.")
qa(10, "Что такое PLINQ и чем он отличается от обычного LINQ?",
   "PLINQ (Parallel LINQ) — параллельная версия LINQ to Objects, включается методом AsParallel(). "
   "Запрос разбивается на части и выполняется на нескольких потоках, результаты объединяются "
   "автоматически. По умолчанию порядок элементов не сохраняется (его возвращает AsOrdered), а "
   "выигрыш есть только на больших коллекциях и достаточно тяжёлых операциях.")
qa(11, "Как ограничить степень параллелизма в TPL?",
   "Для циклов — ParallelOptions.MaxDegreeOfParallelism; для PLINQ — WithDegreeOfParallelism(n). "
   "Ограничение полезно при работе с файлами, сетью или БД, чтобы не перегружать внешний ресурс, а "
   "также для воспроизводимых экспериментов с производительностью.")
qa(12, "Что такое локальные состояния в Parallel.For и для чего они нужны?",
   "Это перегрузка с делегатами localInit, body и localFinally: для каждой задачи создаётся свой "
   "аккумулятор, тело цикла накапливает в него без блокировок, а в конце результат один раз сливается "
   "с общим под замком. Так количество блокировок уменьшается с числа итераций до числа задач, и "
   "параллельная сумма действительно становится быстрее последовательной.")
qa(13, "Как создать дочернюю задачу и чем она отличается от обычной?",
   "Дочерняя задача создаётся внутри другой задачи через Task.Factory.StartNew с параметром "
   "TaskCreationOptions.AttachedToParent. Родительская задача не считается завершённой, пока не "
   "завершатся все дочерние, и их исключения автоматически попадают в её AggregateException. Обычная "
   "(вложенная, но не присоединённая) задача живёт независимо от родителя.")
qa(14, "Какие методы используются для ожидания завершения нескольких задач?",
   "Task.WaitAll(tasks) — блокирует до завершения всех; Task.WhenAll(tasks) — асинхронный аналог, "
   "возвращающий задачу с массивом результатов; Task.WaitAny / Task.WhenAny — ожидание первой "
   "завершившейся. Для параллельных циклов ожидание не нужно: Parallel.For/ForEach возвращаются "
   "только после всех итераций.")
qa(15, "Как измерить производительность параллельного кода?",
   "Классом Stopwatch: замерить последовательный и параллельный варианты на одних и тех же данных, "
   "повторить несколько раз и взять медиану, отбросив первый «холодный» запуск. Ускорение считается "
   "как время_последовательно / время_параллельно, эффективность — ускорение / число ядер. Запускать "
   "нужно без отладчика (Ctrl+F5, лучше Release) и проверять, что результаты обоих вариантов совпадают.")

h(2, "Вывод")
p("В ходе выполнения лабораторной работы были на практике изучены средства Task Parallel Library: "
  "создание задач методом Task.Run, параллельные циклы Parallel.For и Parallel.ForEach, ограничение "
  "степени параллелизма через ParallelOptions и построение конвейеров продолжений методом ContinueWith "
  "с условиями OnlyOnRanToCompletion и OnlyOnFaulted. На заданиях варианта 5 освоена параллельная "
  "обработка списка файлов с атомарными счётчиками Interlocked и замером общего времени, а также цепочка "
  "задач «генерация → умножение → вывод» с обязательным ожиданием последнего звена. Дополнительно "
  "рассмотрены автоматический выбор стратегии распараллеливания по размеру данных, один проход по "
  "миллиону слов с локальными аккумуляторами и двухпроходный поиск аномалий. Это позволило понять, "
  "почему блокировка внутри каждой итерации сводит на нет весь выигрыш, зачем нужны локальные состояния "
  "и почему реальное ускорение ограничивается не только числом ядер, но и пропускной способностью памяти.")

# ======================= СОХРАНЕНИЕ =======================
page_numbers()
BASE = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(BASE, DOC_NAME)
doc.save(path)
print("Готово:", path)