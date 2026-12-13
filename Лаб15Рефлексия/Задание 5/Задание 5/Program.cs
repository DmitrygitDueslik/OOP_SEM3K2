using System;
using System.Reflection;
using System.Security.Cryptography.X509Certificates;

internal class Employee
{
    private string name;
    private string position;
    private decimal salary;

    public Employee()
    {
        name = "Новый сотрудник";
        position = "Стажер";
        salary = 0;
    }

    public Employee(string name, string position, decimal salary)
    {
        this.name = name;
        this.position = position;
        this.salary = salary;
    }

    public void Work(int hours)
    {
        Console.WriteLine($"{name} работает {hours} ч.");
    }

    public void TakeBreak(int minutes = 15)
    {
        Console.WriteLine($"{name} отдыхает {minutes} мин.");
    }

    public string GetInfo()
    {
        return $"{name},{position},{salary} руб";
    }
}

// Класс без конструктора по умолчанию - для сравнения
internal class Manager
{
    private string name;

    public Manager(string name)
    {
        this.name = name;
    }
}

internal class Program
{
    private static string ParamsToString(ParameterInfo[] parameters)
    {
        if (parameters.Length == 0) return "нет";
        string result = "";
        foreach (ParameterInfo p in parameters)
        {
            if (result != "") result += ", ";
            result += $"{p.ParameterType.Name} {p.Name}";
            if (p.IsOptional) result += $" = {p.DefaultValue}";
        }
        return result;
    }

    // Проверка наличия конструктора без параметров
    private static void CheckDefaultConstructor(Type type)
    {
        ConstructorInfo? ctor = type.GetConstructor(Type.EmptyTypes);
        Console.WriteLine($"У класса {type.Name} конструктор по умолчанию: {(ctor != null ? "ЕСТЬ" : "НЕТ")}");
    }

    private static void Main()
    {
        Type type = typeof(Employee);

        // ===== Задание 1: методы и их параметры =====
        Console.WriteLine("=== Задание 1. Методы класса Employee ===\n");
        foreach (MethodInfo method in type.GetMethods())
        {
            if (method.DeclaringType != type) continue; // пропускаем методы, унаследованные от object
            Console.WriteLine($"Метод: {method.Name}");
            Console.WriteLine($"  Возвращает: {method.ReturnType.Name}");
            Console.WriteLine($"  Параметры: {ParamsToString(method.GetParameters())}");
        }

        // ===== Задание 2: конструкторы =====
        Console.WriteLine("\n=== Задание 2. Конструкторы класса Employee ===\n");
        ConstructorInfo[] constructors = type.GetConstructors();
        Console.WriteLine($"Количество конструкторов: {constructors.Length}");
        foreach (ConstructorInfo ctor in constructors)
        {
            Console.WriteLine($"  Конструктор ({ParamsToString(ctor.GetParameters())})");
        }

        Console.WriteLine();
        CheckDefaultConstructor(typeof(Employee));
        CheckDefaultConstructor(typeof(Manager));
    }
}