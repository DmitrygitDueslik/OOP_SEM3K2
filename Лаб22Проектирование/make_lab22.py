# -*- coding: utf-8 -*-
import os
import traceback
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.enum.style import WD_STYLE_TYPE as ST
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = "Lab22_UML_Variant5.docx"
D = Document()
sec = D.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin, sec.right_margin = Cm(3), Cm(1.5)
sec.top_margin = sec.bottom_margin = Cm(2)


def setfont(st, name, size, bold=None):
    st.font.name = name
    st.font.size = Pt(size)
    if bold is not None:
        st.font.bold = bold
    rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), name)


normal = D.styles["Normal"]
setfont(normal, "Times New Roman", 14)
npf = normal.paragraph_format
npf.alignment = AL.JUSTIFY
npf.first_line_indent = Cm(1.25)
npf.line_spacing = 1.5
npf.space_after = Pt(6)

for nm, sz in (("Heading 1", 18), ("Heading 2", 16), ("Heading 3", 14)):
    st = D.styles[nm]
    setfont(st, "Times New Roman", sz, True)
    hf = st.paragraph_format
    hf.first_line_indent = Cm(0)
    hf.line_spacing = 1.5
    hf.space_before = Pt(12)
    hf.space_after = Pt(6)
    hf.keep_with_next = True

for nm in ("Код", "Вывод"):
    st = D.styles.add_style(nm, ST.PARAGRAPH)
    st.base_style = normal
    setfont(st, "Consolas", 10)
    pf = st.paragraph_format
    pf.alignment = AL.LEFT
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_after = Pt(8)


def shade(p, fill):
    e = OxmlElement("w:shd")
    e.set(qn("w:val"), "clear")
    e.set(qn("w:fill"), fill)
    p._p.get_or_add_pPr().append(e)


def box(p, color):
    b = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement("w:" + side)
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "6")
        e.set(qn("w:color"), color)
        b.append(e)
    p._p.get_or_add_pPr().append(b)


def h(lvl, text):
    D.add_heading(text, level=lvl)


def p(text):
    D.add_paragraph(text)


def lead(b, text):
    q = D.add_paragraph()
    q.add_run(b).bold = True
    q.add_run(text)


def code(text):
    q = D.add_paragraph(style="Код")
    box(q, "CCCCCC")
    shade(q, "F4F4F4")
    q.add_run(text.strip("\n"))


def out(text):
    q = D.add_paragraph(style="Вывод")
    box(q, "808080")
    q.add_run(text.strip("\n"))


def cap(text):
    q = D.add_paragraph()
    q.paragraph_format.first_line_indent = Cm(0)
    q.paragraph_format.space_before = Pt(6)
    q.paragraph_format.space_after = Pt(3)
    q.add_run(text).bold = True


def cell(c, text, bold=False, center=False):
    q = c.paragraphs[0]
    q.paragraph_format.first_line_indent = Cm(0)
    q.paragraph_format.line_spacing = 1.0
    q.paragraph_format.space_after = Pt(2)
    if center:
        q.alignment = AL.CENTER
    r = q.add_run(text)
    r.bold = bold
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)


def table(heads, rows):
    t = D.add_table(rows=1, cols=len(heads))
    t.style = "Table Grid"
    for i, x in enumerate(heads):
        cell(t.rows[0].cells[i], x, True)
    for row in rows:
        cs = t.add_row().cells
        for i, x in enumerate(row):
            cell(cs[i], x)
    D.add_paragraph()


def klass(name, attrs, methods):
    t = D.add_table(rows=3, cols=1)
    t.style = "Table Grid"
    t.columns[0].width = Cm(9)
    cell(t.rows[0].cells[0], name, True, True)
    cell(t.rows[1].cells[0], "\n".join(attrs))
    cell(t.rows[2].cells[0], "\n".join(methods))
    D.add_paragraph()


def nums(items):
    for i, x in enumerate(items, 1):
        q = D.add_paragraph()
        q.paragraph_format.left_indent = Cm(0.75)
        q.paragraph_format.first_line_indent = Cm(-0.75)
        q.add_run(str(i) + ". ")
        q.add_run(x)


def qa(i, question, answer):
    q = D.add_paragraph()
    q.paragraph_format.left_indent = Cm(0.75)
    q.paragraph_format.first_line_indent = Cm(-0.75)
    q.add_run(str(i) + ". " + question).bold = True
    a = D.add_paragraph(answer)
    a.paragraph_format.left_indent = Cm(0.75)
    a.paragraph_format.first_line_indent = Cm(0)


def build():
    for line in ("Лабораторная работа №22",
                 "Проектирование. Введение в UML", "Вариант 5"):
        q = D.add_paragraph()
        q.alignment = AL.CENTER
        q.paragraph_format.first_line_indent = Cm(0)
        r = q.add_run(line)
        r.bold = True
        r.font.size = Pt(18)
    D.add_paragraph()
    print("  заголовок готов")

    h(2, "Цель работы")
    p("Изучить основы объектно-ориентированного проектирования и языка "
      "UML. Освоить построение диаграмм классов, вариантов использования "
      "и последовательностей, научиться преобразовывать диаграммы в код "
      "на C# — на примере системы «Аэропорт» (вариант 5).")

    h(2, "Теоретическая основа")
    h(3, "1. UML и группы диаграмм")
    p("UML — унифицированный язык моделирования для визуализации, "
      "спецификации и документирования программных систем. В UML 2.x "
      "выделяют 14 типов диаграмм в двух группах.")
    table(["Группа", "Диаграммы", "Назначение"], [
        ["Структурные", "классов, объектов, компонентов, пакетов",
         "статическая структура системы"],
        ["Поведенческие", "вариантов использования, последовательности, "
         "состояний, деятельности", "поведение системы во времени"],
    ])

    h(3, "2. Диаграмма классов")
    p("Класс изображается прямоугольником из трёх секций: имя, атрибуты, "
      "операции. Видимость обозначается знаками: + public, - private, "
      "# protected. Атрибут записывается как «видимость имя: тип», "
      "операция — «видимость имя(параметры): тип».")
    p("Кратность связи показывает число объектов: 1 — ровно один, "
      "0..1 — ноль или один, 1..* — один и более, 0..* — любое число.")

    h(3, "3. Отношения между классами")
    table(["Отношение", "Обозначение", "Пример в «Аэропорте»"], [
        ["Ассоциация", "сплошная линия", "Рейс — Билет (1 : 0..*)"],
        ["Агрегация", "пустой ромб", "Библиотека — Книги"],
        ["Композиция", "закрашенный ромб", "Авиакомпания — Самолёт"],
        ["Наследование", "пустой треугольник", "Discount → PercentDiscount"],
        ["Реализация", "пунктир + треугольник", "класс реализует интерфейс"],
        ["Зависимость", "пунктирная стрелка", "BookingSystem ..> Flight"],
    ])
    p("Отличие агрегации от композиции — во владении: при композиции "
      "целое само создаёт части и уничтожает их вместе с собой, при "
      "агрегации части передаются извне и живут отдельно.")

    h(3, "4. Диаграмма последовательности")
    p("Показывает обмен сообщениями между объектами во времени. "
      "Элементы: линии жизни, активации, сообщения (сплошная стрелка — "
      "вызов, пунктир — возврат), фреймы loop, alt, opt. Для варианта 5 "
      "нужен сценарий «Пассажир бронирует билет» с четырьмя линиями "
      "жизни: пассажир, система бронирования, рейс, билет.")

    h(3, "5. Преобразование диаграммы в код C#")
    table(["Элемент UML", "Конструкция C#"], [
        ["Класс", "class ИмяКласса"],
        ["Атрибут + / -", "свойство { get; set; } / поле private"],
        ["Операция", "метод с указанной сигнатурой"],
        ["Композиция 1..*", "List<T>, элементы создаются внутри класса"],
        ["Агрегация 0..*", "List<T>, элементы передаются извне"],
        ["Ассоциация 1:1", "свойство ссылочного типа"],
        ["Зависимость", "параметр метода"],
        ["Наследование", "class Child : Parent"],
    ])
    print("  теория готова")

    h(2, "Подготовка проекта в Visual Studio 2026")
    nums([
        "Создать проект «Консольное приложение» (Console App, .NET).",
        "Имя проекта Lab22_Airport, платформа .NET 8.0 или новее.",
        "Пакеты NuGet не нужны: только System и System.Collections.Generic.",
        "Каждый класс удобно оформить отдельным файлом — это прямо "
        "соответствует диаграмме классов.",
        "Диаграммы ниже приведены в табличной форме; при необходимости "
        "их перечерчивают в draw.io, yEd или MS Visio.",
        "Запуск Ctrl+F5. Вывод детерминирован: даты и номера зафиксированы.",
    ])

    h(2, "Примеры решения типовых задач")
    h(3, "Задача 1. Система «Библиотека»: диаграмма классов")
    p("Определить классы Book, Reader, Library, показать атрибуты, "
      "методы и связи, реализовать код по диаграмме.")
    cap("Диаграмма классов (секции: имя / атрибуты / операции)")
    klass("Library",
          ["- books: List<Book>", "- readers: List<Reader>"],
          ["+ AddBook(b: Book): void", "+ AddReader(r: Reader): void",
           "+ BorrowBook(title, name): void", "+ ReturnBook(title): void",
           "+ ShowBooks(): void"])
    klass("Book",
          ["+ Title: string", "+ Author: string", "+ IsAvailable: bool"],
          ["+ Info(): string"])
    klass("Reader", ["+ Name: string"], ["+ Reader(name: string)"])
    cap("Связи между классами")
    table(["Класс A", "Тип связи", "Класс B", "Кратность"], [
        ["Library", "агрегация", "Book", "1 : 0..*"],
        ["Library", "агрегация", "Reader", "1 : 0..*"],
        ["Book", "нет прямой связи", "Reader", "—"],
    ])
    code(r'''
using System;
using System.Collections.Generic;

public class Book
{
    public string Title { get; }
    public string Author { get; }
    public bool IsAvailable { get; set; } = true;
    public Book(string t, string a) { Title = t; Author = a; }
    public string Info() =>
        $"\"{Title}\" - {Author} (" +
        (IsAvailable ? "доступна" : "выдана") + ")";
}

public class Reader
{
    public string Name { get; }
    public Reader(string n) { Name = n; }
}

public class Library
{
    private List<Book> books = new List<Book>();
    private List<Reader> readers = new List<Reader>();

    public void AddBook(Book b)
    {
        books.Add(b);
        Console.WriteLine($"Книга \"{b.Title}\" добавлена");
    }

    public void AddReader(Reader r)
    {
        readers.Add(r);
        Console.WriteLine($"Читатель {r.Name} зарегистрирован");
    }

    public void BorrowBook(string title, string name)
    {
        Book b = books.Find(x => x.Title == title);
        if (b == null)
        { Console.WriteLine("Книга не найдена"); return; }
        if (!readers.Exists(x => x.Name == name))
        { Console.WriteLine("Читатель не найден"); return; }
        if (!b.IsAvailable)
        { Console.WriteLine($"Книга \"{title}\" уже выдана"); return; }
        b.IsAvailable = false;
        Console.WriteLine($"Книга \"{title}\" выдана: {name}");
    }

    public void ReturnBook(string title)
    {
        Book b = books.Find(x => x.Title == title);
        if (b == null || b.IsAvailable)
        { Console.WriteLine("Книга не найдена или уже доступна"); return; }
        b.IsAvailable = true;
        Console.WriteLine($"Книга \"{title}\" возвращена");
    }

    public void ShowBooks()
    {
        Console.WriteLine("\nСписок книг:");
        foreach (Book b in books) Console.WriteLine("  " + b.Info());
    }
}

class Program
{
    static void Main()
    {
        Console.WriteLine("=== Система \"Библиотека\" ===\n");
        Library lib = new Library();
        lib.AddBook(new Book("Война и мир", "Лев Толстой"));
        lib.AddBook(new Book("Мастер и Маргарита", "М. Булгаков"));
        lib.AddReader(new Reader("Иван Петров"));
        lib.AddReader(new Reader("Анна Смирнова"));
        lib.ShowBooks();

        Console.WriteLine("\n--- Выдача книг ---");
        lib.BorrowBook("Война и мир", "Иван Петров");
        lib.BorrowBook("Война и мир", "Анна Смирнова");
        lib.ShowBooks();

        Console.WriteLine("\n--- Возврат книги ---");
        lib.ReturnBook("Война и мир");
        lib.ShowBooks();
    }
}
''')
    cap("Ожидаемый результат выполнения")
    out(r'''
=== Система "Библиотека" ===

Книга "Война и мир" добавлена
Книга "Мастер и Маргарита" добавлена
Читатель Иван Петров зарегистрирован
Читатель Анна Смирнова зарегистрирован

Список книг:
  "Война и мир" - Лев Толстой (доступна)
  "Мастер и Маргарита" - М. Булгаков (доступна)

--- Выдача книг ---
Книга "Война и мир" выдана: Иван Петров
Книга "Война и мир" уже выдана

Список книг:
  "Война и мир" - Лев Толстой (выдана)
  "Мастер и Маргарита" - М. Булгаков (доступна)

--- Возврат книги ---
Книга "Война и мир" возвращена

Список книг:
  "Война и мир" - Лев Толстой (доступна)
  "Мастер и Маргарита" - М. Булгаков (доступна)
''')
    lead("Пояснение: ",
         "Код повторяет диаграмму: три класса, у Library два закрытых "
         "списка (агрегация 1 : 0..*), публичные методы соответствуют "
         "операциям третьей секции. Проверки в BorrowBook — это "
         "альтернативные потоки сценария (книга не найдена, читатель не "
         "найден, книга уже выдана).")

    h(3, "Задача 2. Диаграмма последовательности «Читатель берёт книгу»")
    cap("Диаграмма последовательности (сообщения сверху вниз)")
    table(["№", "От кого", "Кому", "Сообщение"], [
        ["1", "Читатель", "Библиотека", "BorrowBook(название, имя)"],
        ["2", "Библиотека", "Библиотека", "FindBook(название)"],
        ["3", "Библиотека", "Книга", "IsAvailable()"],
        ["4", "Книга", "Библиотека", "true (возврат)"],
        ["5", "Библиотека", "Книга", "IsAvailable = false"],
        ["6", "Библиотека", "Читатель", "книга выдана (возврат)"],
        ["alt", "Библиотека", "Читатель", "отказ: книга уже выдана"],
    ])
    p("Классы используются те же; метод BorrowBook дополнен выводом "
      "каждого шага диаграммы.")
    code(r'''
public void BorrowBook(string title, string name)
{
    Console.WriteLine($"\n>>> Читатель {name} запрашивает \"{title}\"");
    Console.WriteLine("    [Библиотека] Поиск книги в каталоге...");
    Book b = books.Find(x => x.Title == title);
    if (b == null)
    {
        Console.WriteLine("    [Библиотека] Книга не найдена");
        Console.WriteLine("<<< Сценарий завершён: книга не найдена");
        return;
    }
    Console.WriteLine("    [Библиотека] Проверка доступности...");
    if (!b.IsAvailable)
    {
        Console.WriteLine("    [Библиотека] Книга уже выдана");
        Console.WriteLine("<<< Сценарий завершён: книга недоступна");
        return;
    }
    Console.WriteLine("    [Библиотека] Смена статуса на 'выдана'...");
    b.IsAvailable = false;
    Console.WriteLine($"<<< Читатель {name} получил книгу \"{title}\"");
}
''')
    cap("Ожидаемый результат выполнения (три сценария)")
    out(r'''
>>> Читатель Иван запрашивает "Война и мир"
    [Библиотека] Поиск книги в каталоге...
    [Библиотека] Проверка доступности...
    [Библиотека] Смена статуса на 'выдана'...
<<< Читатель Иван получил книгу "Война и мир"

>>> Читатель Анна запрашивает "Война и мир"
    [Библиотека] Поиск книги в каталоге...
    [Библиотека] Проверка доступности...
    [Библиотека] Книга уже выдана
<<< Сценарий завершён: книга недоступна

>>> Читатель Иван запрашивает "Неизвестная книга"
    [Библиотека] Поиск книги в каталоге...
    [Библиотека] Книга не найдена
<<< Сценарий завершён: книга не найдена
''')
    lead("Пояснение: ",
         "Каждая строка вывода — одно сообщение диаграммы. Поиск книги "
         "соответствует сообщению объекта самому себе, обращение к "
         "IsAvailable — сообщению к книге, последняя строка — возврату "
         "результата читателю. Ранние return — ветки фрейма alt.")
    print("  типовые задачи готовы")

    h(2, "Индивидуальное задание (вариант 5)")
    nums([
        "Спроектировать систему «Аэропорт». Классы: Flight, Passenger, "
        "Ticket, Airplane, Airline. Построить диаграмму классов.",
        "Реализовать код с методами поиска рейсов и бронирования билетов.",
        "Построить диаграмму последовательности для сценария «Пассажир "
        "бронирует билет на рейс».",
    ])
    lead("Разбор задания. ",
         "Выделены пять классов предметной области и служебный класс "
         "BookingSystem, который ищет рейсы и оформляет билеты. "
         "Авиакомпания владеет самолётами (композиция: они создаются "
         "внутри Airline) и выполняет рейсы (ассоциация). Рейс хранит "
         "занятые места, билет ссылается на пассажира и рейс. Система "
         "бронирования только использует эти классы — зависимость.")

    h(3, "Диаграмма классов системы «Аэропорт»")
    klass("Airline",
          ["+ Name: string", "+ Code: string",
           "- airplanes: List<Airplane>", "- flights: List<Flight>"],
          ["+ AddAirplane(model, reg, seats): Airplane",
           "+ AddFlight(...): Flight",
           "+ Flights: IReadOnlyList<Flight>"])
    klass("Airplane",
          ["+ Model: string", "+ Registration: string",
           "+ Capacity: int"],
          ["+ GetInfo(): string"])
    klass("Flight",
          ["+ Number: string", "+ From: string", "+ To: string",
           "+ Departure: DateTime", "+ Price: double",
           "- occupied: HashSet<int>"],
          ["+ FreeSeats: int", "+ IsSeatFree(seat): bool",
           "+ ReserveSeat(seat): bool", "+ ReleaseSeat(seat): void",
           "+ GetInfo(): string"])
    klass("Passenger",
          ["+ FullName: string", "+ Passport: string"],
          ["+ GetInfo(): string"])
    klass("Ticket",
          ["+ Number: string", "+ Seat: int", "+ Price: double",
           "+ Status: TicketStatus"],
          ["+ Cancel(): void", "+ GetInfo(): string"])
    klass("BookingSystem",
          ["- airlines: List<Airline>", "- tickets: List<Ticket>"],
          ["+ FindFlights(from, to, date): List<Flight>",
           "+ BookTicket(p, f, seat): Ticket",
           "+ CancelTicket(t): void", "+ ShowTickets(): void"])
    cap("Связи между классами")
    table(["Класс A", "Тип связи", "Класс B", "Кратность"], [
        ["Airline", "композиция", "Airplane", "1 : 1..*"],
        ["Airline", "ассоциация", "Flight", "1 : 0..*"],
        ["Airplane", "ассоциация", "Flight", "1 : 0..*"],
        ["Flight", "ассоциация", "Ticket", "1 : 0..*"],
        ["Passenger", "ассоциация", "Ticket", "1 : 0..*"],
        ["BookingSystem", "зависимость", "Flight, Ticket", "—"],
    ])

    h(3, "Диаграмма вариантов использования")
    table(["Актор", "Вариант использования", "Связь"], [
        ["Пассажир", "Найти рейс", "ассоциация"],
        ["Пассажир", "Забронировать билет", "ассоциация"],
        ["Пассажир", "Оплатить билет", "ассоциация"],
        ["Пассажир", "Отменить бронь", "ассоциация"],
        ["Администратор", "Управлять рейсами", "ассоциация"],
        ["Забронировать билет", "Проверить наличие мест", "include"],
        ["Применить скидку", "Оплатить билет", "extend"],
    ])

    h(3, "Диаграмма последовательности бронирования")
    table(["№", "От кого", "Кому", "Сообщение"], [
        ["1", "Пассажир", "Система", "FindFlights(Москва, Сочи, дата)"],
        ["2", "Система", "Рейс", "GetInfo()"],
        ["3", "Рейс", "Система", "сведения о рейсе (возврат)"],
        ["4", "Система", "Пассажир", "список рейсов (возврат)"],
        ["5", "Пассажир", "Система", "BookTicket(пассажир, рейс, 12)"],
        ["6", "Система", "Рейс", "IsSeatFree(12)"],
        ["7", "Рейс", "Система", "true (возврат)"],
        ["8", "Система", "Билет", "new Ticket(...)"],
        ["9", "Билет", "Система", "ticket (возврат)"],
        ["10", "Система", "Рейс", "ReserveSeat(12)"],
        ["11", "Система", "Пассажир", "билет TK-0001 (возврат)"],
        ["alt", "Система", "Пассажир", "отказ: место занято"],
    ])

    h(3, "Программная реализация")
    code(r'''
using System;
using System.Collections.Generic;

public enum TicketStatus { Booked, Cancelled }

public class Airplane
{
    public string Model { get; }
    public string Registration { get; }
    public int Capacity { get; }
    public Airplane(string m, string r, int c)
    { Model = m; Registration = r; Capacity = c; }
    public string GetInfo() =>
        $"{Model} ({Registration}), мест: {Capacity}";
}

public class Flight
{
    private HashSet<int> occupied = new HashSet<int>();
    public string Number { get; }
    public string From { get; }
    public string To { get; }
    public DateTime Departure { get; }
    public double Price { get; }
    public Airplane Plane { get; }

    public Flight(string n, string f, string t,
                  DateTime d, double p, Airplane pl)
    {
        Number = n; From = f; To = t;
        Departure = d; Price = p; Plane = pl;
    }

    public int FreeSeats => Plane.Capacity - occupied.Count;
    public bool IsSeatFree(int s) =>
        s >= 1 && s <= Plane.Capacity && !occupied.Contains(s);
    public bool ReserveSeat(int s) => IsSeatFree(s) && occupied.Add(s);
    public void ReleaseSeat(int s) => occupied.Remove(s);
    public string GetInfo() =>
        $"{Number} {From} -> {To}  {Departure:dd.MM.yyyy HH:mm}  " +
        $"{Price} руб.  свободно мест: {FreeSeats}";
}

public class Airline
{
    private List<Airplane> airplanes = new List<Airplane>();
    private List<Flight> flights = new List<Flight>();
    public string Name { get; }
    public string Code { get; }
    public IReadOnlyList<Flight> Flights => flights;
    public Airline(string n, string c) { Name = n; Code = c; }

    // самолёт создаётся внутри авиакомпании - композиция
    public Airplane AddAirplane(string m, string r, int seats)
    {
        Airplane pl = new Airplane(m, r, seats);
        airplanes.Add(pl);
        Console.WriteLine($"  Самолёт {pl.GetInfo()} принят в парк {Name}");
        return pl;
    }

    public Flight AddFlight(string n, string f, string t,
                            DateTime d, double price, Airplane pl)
    {
        Flight fl = new Flight(n, f, t, d, price, pl);
        flights.Add(fl);
        Console.WriteLine($"  Рейс {n} {f} -> {t} добавлен");
        return fl;
    }
}

public class Passenger
{
    public string FullName { get; }
    public string Passport { get; }
    public Passenger(string n, string p) { FullName = n; Passport = p; }
    public string GetInfo() => $"{FullName} (паспорт {Passport})";
}

public class Ticket
{
    private static int counter = 0;
    public string Number { get; }
    public Passenger Passenger { get; }
    public Flight Flight { get; }
    public int Seat { get; }
    public double Price { get; }
    public TicketStatus Status { get; private set; }

    public Ticket(Passenger p, Flight f, int seat)
    {
        Number = $"TK-{++counter:D4}";
        Passenger = p; Flight = f; Seat = seat;
        Price = f.Price; Status = TicketStatus.Booked;
    }

    public void Cancel()
    {
        if (Status == TicketStatus.Cancelled) return;
        Status = TicketStatus.Cancelled;
        Flight.ReleaseSeat(Seat);
    }

    public string GetInfo() =>
        $"{Number}: {Passenger.FullName}, рейс {Flight.Number}, " +
        $"место {Seat}, {Price} руб. [{Status}]";
}

public class BookingSystem
{
    private List<Airline> airlines = new List<Airline>();
    private List<Ticket> tickets = new List<Ticket>();

    public void Register(Airline a) => airlines.Add(a);

    public List<Flight> FindFlights(string from, string to, DateTime day)
    {
        List<Flight> found = new List<Flight>();
        foreach (Airline a in airlines)
            foreach (Flight f in a.Flights)
                if (f.From == from && f.To == to &&
                    f.Departure.Date == day.Date)
                    found.Add(f);
        return found;
    }

    public Ticket BookTicket(Passenger p, Flight f, int seat)
    {
        Console.WriteLine($"  Запрос: {p.FullName}, рейс {f.Number}, " +
                          $"место {seat}");
        if (!f.IsSeatFree(seat))
        {
            Console.WriteLine("  Отказ: место занято или не существует");
            return null;
        }
        Ticket t = new Ticket(p, f, seat);
        f.ReserveSeat(seat);
        tickets.Add(t);
        Console.WriteLine($"  Выдан билет {t.Number}");
        return t;
    }

    public void CancelTicket(Ticket t)
    {
        t.Cancel();
        Console.WriteLine($"  Билет {t.Number} отменён, " +
                          $"место {t.Seat} освобождено");
    }

    public void ShowTickets()
    {
        foreach (Ticket t in tickets)
            Console.WriteLine("  " + t.GetInfo());
    }
}

class Program
{
    static void Main()
    {
        Console.WriteLine("=== СИСТЕМА \"АЭРОПОРТ\" (вариант 5) ===");
        Console.WriteLine("\n--- Регистрация авиакомпании и парка ---");
        Airline su = new Airline("Аэрофлот", "SU");
        Airplane a320 = su.AddAirplane("Airbus A320", "VP-BWD", 150);
        Airplane b737 = su.AddAirplane("Boeing 737", "VQ-BJP", 120);

        DateTime day = new DateTime(2026, 12, 10);
        Flight f1 = su.AddFlight("SU-101", "Москва", "Сочи",
                                 day.AddHours(8.5), 8500, a320);
        Flight f2 = su.AddFlight("SU-205", "Москва", "Сочи",
                                 day.AddHours(19.75), 12300, b737);
        su.AddFlight("SU-310", "Москва", "Казань",
                     day.AddHours(11), 4200, a320);

        BookingSystem sys = new BookingSystem();
        sys.Register(su);

        Console.WriteLine("\n--- Поиск рейсов Москва -> Сочи ---");
        List<Flight> found = sys.FindFlights("Москва", "Сочи", day);
        foreach (Flight f in found) Console.WriteLine("  " + f.GetInfo());
        Console.WriteLine($"Найдено рейсов: {found.Count}");

        Passenger ivan = new Passenger("Иван Петров", "4510 123456");
        Passenger anna = new Passenger("Анна Смирнова", "4511 654321");
        Passenger oleg = new Passenger("Олег Кузнецов", "4512 112233");

        Console.WriteLine("\n--- Бронирование билетов ---");
        Ticket t1 = sys.BookTicket(ivan, f1, 12);
        sys.BookTicket(anna, f1, 12);
        sys.BookTicket(anna, f1, 14);
        sys.BookTicket(oleg, f2, 7);

        Console.WriteLine("\n--- Поиск рейсов Москва -> Париж ---");
        if (sys.FindFlights("Москва", "Париж", day).Count == 0)
            Console.WriteLine("Рейсы не найдены");

        Console.WriteLine("\n--- Список билетов ---");
        sys.ShowTickets();
        Console.WriteLine($"Свободных мест на SU-101: {f1.FreeSeats}");

        Console.WriteLine("\n--- Отмена билета TK-0001 ---");
        sys.CancelTicket(t1);
        Console.WriteLine($"Свободных мест на SU-101: {f1.FreeSeats}");
        Console.WriteLine("  " + t1.GetInfo());
    }
}
''')
    cap("Ожидаемый результат выполнения")
    out(r'''
=== СИСТЕМА "АЭРОПОРТ" (вариант 5) ===

--- Регистрация авиакомпании и парка ---
  Самолёт Airbus A320 (VP-BWD), мест: 150 принят в парк Аэрофлот
  Самолёт Boeing 737 (VQ-BJP), мест: 120 принят в парк Аэрофлот
  Рейс SU-101 Москва -> Сочи добавлен
  Рейс SU-205 Москва -> Сочи добавлен
  Рейс SU-310 Москва -> Казань добавлен

--- Поиск рейсов Москва -> Сочи ---
  SU-101 Москва -> Сочи  10.12.2026 08:30  8500 руб.  свободно мест: 150
  SU-205 Москва -> Сочи  10.12.2026 19:45  12300 руб.  свободно мест: 120
Найдено рейсов: 2

--- Бронирование билетов ---
  Запрос: Иван Петров, рейс SU-101, место 12
  Выдан билет TK-0001
  Запрос: Анна Смирнова, рейс SU-101, место 12
  Отказ: место занято или не существует
  Запрос: Анна Смирнова, рейс SU-101, место 14
  Выдан билет TK-0002
  Запрос: Олег Кузнецов, рейс SU-205, место 7
  Выдан билет TK-0003

--- Поиск рейсов Москва -> Париж ---
Рейсы не найдены

--- Список билетов ---
  TK-0001: Иван Петров, рейс SU-101, место 12, 8500 руб. [Booked]
  TK-0002: Анна Смирнова, рейс SU-101, место 14, 8500 руб. [Booked]
  TK-0003: Олег Кузнецов, рейс SU-205, место 7, 12300 руб. [Booked]
Свободных мест на SU-101: 148

--- Отмена билета TK-0001 ---
  Билет TK-0001 отменён, место 12 освобождено
Свободных мест на SU-101: 149
  TK-0001: Иван Петров, рейс SU-101, место 12, 8500 руб. [Cancelled]
''')
    lead("Пояснение: ",
         "Самолёты создаются методом AddAirplane внутри авиакомпании — "
         "это композиция. Рейсы отдаются наружу только для чтения через "
         "IReadOnlyList (ассоциация 1 : 0..*). Занятые места хранятся в "
         "HashSet<int>, поэтому проверка и резервирование выполняются за "
         "константное время, а свободные места считаются как вместимость "
         "минус размер множества. Метод BookTicket по шагам совпадает с "
         "диаграммой последовательности: проверка места, создание "
         "билета, резервирование, возврат билета; ветка отказа — нижняя "
         "часть фрейма alt. После отмены место возвращается рейсу, "
         "поэтому свободных мест становится 149.")
    print("  вариант 5 готов")

    h(2, "Задачи повышенной трудности")
    p("Из пяти задач разобраны две: иерархия наследования для типов "
      "скидок и модель банкомата с диаграммой состояний транзакции.")

    h(3, "Задача 2. Интернет-магазин с типами скидок")
    cap("Диаграмма классов (наследование)")
    table(["Класс", "Базовый класс", "Особенность"], [
        ["Discount «abstract»", "—", "abstract Apply(total, count)"],
        ["PercentDiscount", "Discount", "процент от суммы"],
        ["FixedDiscount", "Discount", "фиксированная сумма"],
        ["QuantityDiscount", "Discount", "при количестве от N"],
        ["LoyaltyDiscount", "Discount", "при стаже клиента от N лет"],
    ])
    code(r'''
using System;
using System.Collections.Generic;

public class Product
{
    public string Name { get; }
    public decimal Price { get; }
    public Product(string n, decimal p) { Name = n; Price = p; }
}

public class Customer
{
    public string Name { get; }
    public int Years { get; }
    public Customer(string n, int y) { Name = n; Years = y; }
}

public class Cart
{
    private List<(Product p, int q)> items = new List<(Product, int)>();
    public void Add(Product p, int q) => items.Add((p, q));
    public int Count
    { get { int n = 0; foreach (var i in items) n += i.q; return n; } }
    public decimal Total
    {
        get
        {
            decimal s = 0;
            foreach (var i in items) s += i.p.Price * i.q;
            return s;
        }
    }
}

public abstract class Discount
{
    public string Name { get; protected set; } = "";
    public abstract decimal Apply(decimal total, int count, Customer c);
}

public class PercentDiscount : Discount
{
    private decimal percent;
    public PercentDiscount(decimal p)
    { Name = "Процентная"; percent = p; }
    public override decimal Apply(decimal t, int n, Customer c) =>
        t * percent / 100m;
}

public class FixedDiscount : Discount
{
    private decimal amount;
    public FixedDiscount(decimal a)
    { Name = "Фиксированная"; amount = a; }
    public override decimal Apply(decimal t, int n, Customer c) =>
        Math.Min(amount, t);
}

public class QuantityDiscount : Discount
{
    private int min; private decimal percent;
    public QuantityDiscount(int m, decimal p)
    { Name = "За количество"; min = m; percent = p; }
    public override decimal Apply(decimal t, int n, Customer c) =>
        n >= min ? t * percent / 100m : 0m;
}

public class LoyaltyDiscount : Discount
{
    private int min; private decimal percent;
    public LoyaltyDiscount(int m, decimal p)
    { Name = "Постоянному клиенту"; min = m; percent = p; }
    public override decimal Apply(decimal t, int n, Customer c) =>
        c.Years >= min ? t * percent / 100m : 0m;
}

class Program
{
    static void Main()
    {
        Console.WriteLine("=== МАГАЗИН: типы скидок ===\n");
        Cart cart = new Cart();
        cart.Add(new Product("Чай", 150m), 2);
        cart.Add(new Product("Кофе", 420m), 1);
        cart.Add(new Product("Печенье", 90m), 3);
        Customer c = new Customer("Анна Смирнова", 5);
        Console.WriteLine($"Товаров: {cart.Count}, сумма: {cart.Total:F2}");

        List<Discount> list = new List<Discount>
        {
            new PercentDiscount(10m), new FixedDiscount(500m),
            new QuantityDiscount(5, 15m), new LoyaltyDiscount(3, 7m)
        };
        decimal best = 0m; string name = "нет";
        Console.WriteLine();
        foreach (Discount d in list)
        {
            decimal v = d.Apply(cart.Total, cart.Count, c);
            Console.WriteLine($"  {d.Name,-22} {v,8:F2} руб.");
            if (v > best) { best = v; name = d.Name; }
        }
        Console.WriteLine($"\nВыбрана скидка: {name}");
        Console.WriteLine($"Итого к оплате: {cart.Total - best:F2} руб.");
    }
}
''')
    cap("Ожидаемый результат выполнения")
    out(r'''
=== МАГАЗИН: типы скидок ===

Товаров: 6, сумма: 990,00

  Процентная                99,00 руб.
  Фиксированная            500,00 руб.
  За количество            148,50 руб.
  Постоянному клиенту       69,30 руб.

Выбрана скидка: Фиксированная
Итого к оплате: 490,00 руб.
''')
    lead("Пояснение: ",
         "Абстрактный Discount задаёт общий контракт Apply, наследники "
         "переопределяют его по-своему — полиморфизм: цикл вызывает "
         "Apply, не зная конкретного типа. Сумма корзины "
         "2*150 + 420 + 3*90 = 990 руб.; 10 % = 99, 15 % = 148,50, "
         "7 % = 69,30. Тип decimal нужен, чтобы деньги считались без "
         "двоичной погрешности.")

    h(3, "Задача 5. Банкомат и диаграмма состояний транзакции")
    cap("Диаграмма состояний объекта Transaction")
    table(["Из состояния", "В состояние", "Событие / условие"], [
        ["(начало)", "Created", "создание транзакции"],
        ["Created", "Checking", "запуск проверки"],
        ["Checking", "Executing", "PIN верен, лимиты пройдены"],
        ["Checking", "Rejected", "неверный PIN или превышен лимит"],
        ["Executing", "Completed", "средства списаны"],
        ["Executing", "Rejected", "недостаточно средств"],
    ])
    code(r'''
using System;
using System.Collections.Generic;

public enum TxState { Created, Checking, Executing, Completed, Rejected }

public class Account
{
    public string Bank { get; }
    public decimal Balance { get; private set; }
    public Account(string b, decimal s) { Bank = b; Balance = s; }
    public bool Withdraw(decimal s)
    {
        if (s > Balance) return false;
        Balance -= s; return true;
    }
}

public class Card
{
    public string Number { get; }
    private string pin;
    public Account Account { get; }
    public Card(string n, string p, Account a)
    { Number = n; pin = p; Account = a; }
    public bool CheckPin(string p) => p == pin;
}

public class Transaction
{
    private static int counter;
    public string Id { get; } = $"T-{++counter:D4}";
    public decimal Amount { get; }
    public decimal Fee { get; private set; }
    public string Reason { get; private set; } = "";
    public List<TxState> History { get; } = new List<TxState>();
    public Transaction(decimal a) { Amount = a; Move(TxState.Created); }
    public void Move(TxState s, string r = "")
    { History.Add(s); Reason = r; }
    public void SetFee(decimal f) => Fee = f;
    public TxState State => History[History.Count - 1];
    public string Path() => string.Join(" -> ", History);
}

public class ATM
{
    public string Bank { get; }
    private const decimal MaxOp = 5000m;
    public ATM(string b) { Bank = b; }

    public Transaction Withdraw(Card card, string pin, decimal sum)
    {
        Transaction t = new Transaction(sum);
        t.Move(TxState.Checking);
        if (!card.CheckPin(pin))
        { t.Move(TxState.Rejected, "неверный PIN"); return t; }
        if (sum > MaxOp)
        { t.Move(TxState.Rejected, "превышен лимит операции"); return t; }
        decimal fee = card.Account.Bank == Bank
            ? 0m : Math.Max(100m, sum * 0.01m);
        t.SetFee(fee);
        t.Move(TxState.Executing);
        if (!card.Account.Withdraw(sum + fee))
        { t.Move(TxState.Rejected, "недостаточно средств"); return t; }
        t.Move(TxState.Completed);
        return t;
    }
}

class Program
{
    static void Report(Transaction t, Account a)
    {
        Console.WriteLine($"  {t.Id}: {t.Path()}");
        if (t.State == TxState.Completed)
            Console.WriteLine($"  Выдано {t.Amount:F0}, комиссия " +
                              $"{t.Fee:F0}, остаток {a.Balance:F0}");
        else
            Console.WriteLine($"  Отказ: {t.Reason}");
        Console.WriteLine();
    }

    static void Main()
    {
        Console.WriteLine("=== БАНКОМАТ: снятие и лимиты ===\n");
        ATM atm = new ATM("Альфа");
        Account own = new Account("Альфа", 15000m);
        Account other = new Account("Бета", 10000m);
        Card c1 = new Card("2202...1111", "1234", own);
        Card c2 = new Card("5555...2222", "4321", other);

        Console.WriteLine("1) Снятие 3000 в своём банке");
        Report(atm.Withdraw(c1, "1234", 3000m), own);
        Console.WriteLine("2) Снятие 7000 - больше лимита");
        Report(atm.Withdraw(c1, "1234", 7000m), own);
        Console.WriteLine("3) Снятие 4000");
        Report(atm.Withdraw(c1, "1234", 4000m), own);
        Console.WriteLine("4) Снятие 2000 в чужом банке");
        Report(atm.Withdraw(c2, "4321", 2000m), other);
        Console.WriteLine("5) Неверный PIN");
        Report(atm.Withdraw(c1, "0000", 1000m), own);
    }
}
''')
    cap("Ожидаемый результат выполнения")
    out(r'''
=== БАНКОМАТ: снятие и лимиты ===

1) Снятие 3000 в своём банке
  T-0001: Created -> Checking -> Executing -> Completed
  Выдано 3000, комиссия 0, остаток 12000

2) Снятие 7000 - больше лимита
  T-0002: Created -> Checking -> Rejected
  Отказ: превышен лимит операции

3) Снятие 4000
  T-0003: Created -> Checking -> Executing -> Completed
  Выдано 4000, комиссия 0, остаток 8000

4) Снятие 2000 в чужом банке
  T-0004: Created -> Checking -> Executing -> Completed
  Выдано 2000, комиссия 100, остаток 7900

5) Неверный PIN
  T-0005: Created -> Checking -> Rejected
  Отказ: неверный PIN
''')
    lead("Пояснение: ",
         "Состояния хранятся в перечислении TxState, а список History "
         "позволяет напечатать реальный путь объекта — это развёртка "
         "диаграммы состояний. Комиссия в чужом банке: 1 % от суммы, но "
         "не менее 100 руб., для 2000 это max(100; 20) = 100, поэтому "
         "списывается 2100. Проверки идут в порядке диаграммы, поэтому "
         "сумма 7000 отклоняется на этапе Checking.")
    print("  повышенные задачи готовы")

    h(2, "Вопросы для самоконтроля")
    qa(1, "Что такое UML и для каких целей он используется?",
       "Унифицированный язык моделирования для визуализации, "
       "спецификации, конструирования и документирования систем. "
       "Даёт стандартные обозначения, понятные заказчику и разработчику.")
    qa(2, "Какие типы диаграмм UML вы знаете?",
       "14 типов в двух группах. Структурные: классов, объектов, "
       "компонентов, составной структуры, пакетов, развёртывания. "
       "Поведенческие: вариантов использования, последовательности, "
       "коммуникации, состояний, деятельности, временные, обзора.")
    qa(3, "Из каких элементов состоит диаграмма классов?",
       "Из классов (три секции: имя, атрибуты, операции), интерфейсов "
       "и абстрактных классов со стереотипами, отношений с кратностью "
       "и ролями, пакетов и примечаний.")
    qa(4, "Какие отношения между классами существуют?",
       "Ассоциация, агрегация, композиция, наследование, реализация "
       "интерфейса, зависимость. Примеры: Рейс — Билет (ассоциация), "
       "Авиакомпания — Самолёт (композиция), Discount → PercentDiscount "
       "(наследование), BookingSystem ..> Flight (зависимость).")
    qa(5, "Что означает кратность связи?",
       "Число объектов, участвующих в связи: 1, 0..1, 1..*, 0..*, 2..5. "
       "Запись «Рейс 1 — Билет 0..*» означает, что у рейса может быть "
       "много билетов, но билет относится ровно к одному рейсу.")
    qa(6, "Чем отличается агрегация от композиции?",
       "При композиции часть не живёт без целого: целое создаёт и "
       "уничтожает её само. При агрегации части передаются извне и "
       "переживают целое. В коде: создание внутри класса против "
       "приёма готовых объектов в коллекцию.")
    qa(7, "Для чего используется диаграмма последовательности?",
       "Показывает обмен сообщениями между объектами во времени в "
       "рамках одного сценария. Помогает спроектировать логику метода "
       "и найти альтернативные и исключительные потоки.")
    qa(8, "Какие элементы содержит диаграмма последовательности?",
       "Акторов и объекты, линии жизни, активации, сообщения (вызовы и "
       "возвраты), фреймы loop, alt, opt, par, метки создания и "
       "уничтожения объектов.")
    qa(9, "Что такое диаграмма вариантов использования?",
       "Описание функциональных требований глазами пользователя: "
       "акторы (роли), варианты использования (овалы) и граница "
       "системы. Согласовывает с заказчиком, что система должна делать.")
    qa(10, "Какие отношения используются в диаграмме вариантов?",
       "Ассоциация актора с вариантом, include — обязательное включение, "
       "extend — необязательное расширение при условии, обобщение "
       "акторов и вариантов.")
    qa(11, "Как преобразовать диаграмму классов в код на C#?",
       "Класс в class; атрибуты в поля и свойства с нужной видимостью; "
       "операции в методы; кратность 1..* и 0..* в List<T>; ассоциация "
       "1:1 в ссылку; наследование в список базовых типов; зависимость "
       "в параметр метода.")
    qa(12, "Как выбрать уровень детализации диаграммы?",
       "По задаче: для заказчика — крупные блоки без приватных полей, "
       "для кода — полный состав атрибутов и сигнатур. Лучше несколько "
       "диаграмм по подсистемам, чем одна перегруженная; на диаграмме "
       "последовательности — один сценарий.")

    h(2, "Вывод")
    p("В ходе работы изучены основы объектно-ориентированного "
      "проектирования и языка UML: построены диаграмма классов, "
      "диаграмма вариантов использования и диаграмма последовательности "
      "для системы «Аэропорт», а также диаграмма состояний транзакции "
      "банкомата. Освоены обозначения классов и модификаторов доступа, "
      "кратность связей и различие между ассоциацией, агрегацией, "
      "композицией, наследованием и зависимостью. Диаграмма классов "
      "напрямую преобразована в код на C#: классы Flight, Passenger, "
      "Ticket, Airplane, Airline и BookingSystem, методы поиска рейсов "
      "и бронирования. Сценарий бронирования в коде по шагам совпал с "
      "диаграммой последовательности, включая ветку отказа. Это "
      "показало, что диаграмма — инструмент проектирования, который "
      "определяет структуру классов ещё до реализации.")


print("Сборка документа...")
try:
    build()
    print("Содержимое собрано полностью")
except Exception:
    print("ОШИБКА при сборке (документ всё равно будет сохранён):")
    traceback.print_exc()

here = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(here, OUT)
D.save(path)
print("ФАЙЛ СОХРАНЁН:", path)