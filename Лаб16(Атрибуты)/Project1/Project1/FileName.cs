using System;
using System.Reflection;

// ===== Задание 1: атрибут с информацией о классе =====
[AttributeUsage(AttributeTargets.Class, AllowMultiple = false)]
internal class ClassInfoAttribute : Attribute
{
    public string ClassName { get; }
    public string Description { get; }

    public ClassInfoAttribute(string className, string description)
    {
        ClassName = className;
        Description = description;
    }
}

// ===== Задание 2: атрибут повтора вызова метода =====
[AttributeUsage(AttributeTargets.Method, AllowMultiple = false)]
internal class RepeatAttribute : Attribute
{
    public int Times { get; }

    public RepeatAttribute(int times)
    {
        Times = times;
    }
}

// Классы, помеченные атрибутом ClassInfo
[ClassInfo("Студент", "Хранит данные о студенте университета")]
internal class Student
{
    public string Name = "Иван";
}

[ClassInfo("Калькулятор", "Выполняет арифметические операции")]
internal class Calculator
{
}

// Класс без атрибута - в отчёт не попадёт
internal class Helper
{
}

// Класс с методами, помеченными атрибутом Repeat
[ClassInfo("Приветствия", "Демонстрирует атрибут Repeat")]
internal class Greeter
{
    [Repeat(3)]
    public void SayHello()
    {
        Console.WriteLine("    Привет!");
    }

    [Repeat(2)]
    public void Beep()
    {
        Console.WriteLine("    Бип");
    }

    public void SayBye() // без атрибута - вызывается один раз
    {
        Console.WriteLine("    Пока!");
    }
}

internal class Program
{
    // Задание 1: вывести все классы сборки с атрибутом ClassInfo
    private static void PrintClassInfo()
    {
        Assembly assembly = Assembly.GetExecutingAssembly();
        foreach (Type type in assembly.GetTypes())
        {
            ClassInfoAttribute? info = type.GetCustomAttribute<ClassInfoAttribute>();
            if (info != null)
            {
                Console.WriteLine($"Класс {type.Name}: \"{info.ClassName}\" - {info.Description}");
            }
        }
    }

    // Задание 2: вызвать каждый метод столько раз, сколько указано в атрибуте Repeat
    private static void RunMethods(object obj)
    {
        Type type = obj.GetType();
        foreach (MethodInfo method in type.GetMethods())
        {
            if (method.DeclaringType != type) continue; // только методы самого класса

            RepeatAttribute? repeat = method.GetCustomAttribute<RepeatAttribute>();
            int times = repeat != null ? repeat.Times : 1;

            Console.WriteLine($"  {method.Name} (вызовов: {times})");
            for (int i = 0; i < times; i++)
            {
                method.Invoke(obj, null);
            }
        }
    }

    private static void Main()
    {
        Console.WriteLine("=== Задание 1. Классы с атрибутом ClassInfo ===\n");
        PrintClassInfo();

        Console.WriteLine("\n=== Задание 2. Атрибут Repeat ===\n");
        RunMethods(new Greeter());
    }
}