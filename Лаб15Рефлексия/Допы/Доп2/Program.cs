using System;
using System.Reflection;

internal class Person
{
    public string Name { get; set; } = "";
    public int Age { get; set; }
    public string City { get; set; } = "";
}

internal class Car
{
    public string Model { get; set; } = "";
    public int Year { get; set; }
}

internal class Program
{
    // Сравнивает значения всех публичных свойств двух объектов
    private static bool CompareObjects(object a, object b)
    {
        Type type = a.GetType();
        if (type != b.GetType())
        {
            Console.WriteLine($"  Разные типы: {type.Name} и {b.GetType().Name}");
            return false;
        }

        bool equal = true;
        foreach (PropertyInfo prop in type.GetProperties())
        {
            object? valueA = prop.GetValue(a);
            object? valueB = prop.GetValue(b);
            if (!Equals(valueA, valueB))
            {
                Console.WriteLine($"  Отличается {prop.Name}: {valueA} != {valueB}");
                equal = false;
            }
        }
        return equal;
    }

    private static void Main()
    {
        Person p1 = new Person { Name = "Анна", Age = 20, City = "Минск" };
        Person p2 = new Person { Name = "Анна", Age = 20, City = "Минск" };
        Person p3 = new Person { Name = "Анна", Age = 21, City = "Брест" };
        Car car = new Car { Model = "Lada", Year = 2020 };

        Console.WriteLine("p1 и p2:");
        Console.WriteLine($"  Результат: {CompareObjects(p1, p2)}");
        Console.WriteLine($"  Для сравнения p1 == p2 (по ссылке): {p1 == p2}");

        Console.WriteLine("\np1 и p3:");
        Console.WriteLine($"  Результат: {CompareObjects(p1, p3)}");

        Console.WriteLine("\np1 и car:");
        Console.WriteLine($"  Результат: {CompareObjects(p1, car)}");
    }
}