using System;
using System.Collections.Generic;
using System.Reflection;

// Помечает свойства, за изменениями которых нужно следить
[AttributeUsage(AttributeTargets.Property)]
internal class TrackChangesAttribute : Attribute
{
}

internal class Employee
{
    [TrackChanges] public string Name { get; set; } = "";
    [TrackChanges] public string Position { get; set; } = "";
    [TrackChanges] public decimal Salary { get; set; }
    public string Note { get; set; } = ""; // не отслеживается
}

internal class ChangeTracker
{
    private object target;
    private Dictionary<string, object?> saved = new Dictionary<string, object?>();

    public ChangeTracker(object target)
    {
        this.target = target;
        AcceptChanges(); // запоминаем начальные значения
    }

    // Отслеживаемые свойства объекта
    private IEnumerable<PropertyInfo> TrackedProperties()
    {
        foreach (PropertyInfo p in target.GetType().GetProperties())
            if (p.IsDefined(typeof(TrackChangesAttribute)))
                yield return p;
    }

    // Список изменений: "Свойство: было -> стало"
    public List<string> GetChanges()
    {
        List<string> changes = new List<string>();
        foreach (PropertyInfo p in TrackedProperties())
        {
            object? oldValue = saved[p.Name];
            object? newValue = p.GetValue(target);
            if (!Equals(oldValue, newValue))
                changes.Add($"{p.Name}: {oldValue} -> {newValue}");
        }
        return changes;
    }

    // Текущие значения становятся новой точкой отсчёта
    public void AcceptChanges()
    {
        foreach (PropertyInfo p in TrackedProperties())
            saved[p.Name] = p.GetValue(target);
    }
}

internal class Program
{
    private static void Print(ChangeTracker tracker)
    {
        List<string> changes = tracker.GetChanges();
        if (changes.Count == 0)
            Console.WriteLine("  изменений нет");
        foreach (string c in changes)
            Console.WriteLine("  " + c);
    }

    private static void Main()
    {
        Employee emp = new Employee { Name = "Иванов", Position = "Программист", Salary = 100000, Note = "-" };
        ChangeTracker tracker = new ChangeTracker(emp);

        emp.Position = "Ведущий программист";
        emp.Salary = 130000;
        emp.Note = "повышение"; // не отслеживается - в изменения не попадёт

        Console.WriteLine("Изменения после повышения:");
        Print(tracker);

        tracker.AcceptChanges();
        Console.WriteLine("\nПосле AcceptChanges:");
        Print(tracker);

        emp.Name = "Иванов-Петров";
        Console.WriteLine("\nПосле смены фамилии:");
        Print(tracker);
    }
}