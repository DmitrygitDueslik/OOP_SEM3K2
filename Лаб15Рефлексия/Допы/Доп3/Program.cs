using System;
using System.Reflection;

internal class Printer
{
    public void Print(string text)
    { }

    public void Print(string text, int copies)
    { }

    private void Print(int pageNumber)
    { }

    protected bool Print() => true;

    public static void Print(string text, bool color)
    { }

    public void Scan()
    { }
}

internal class Program
{
    private static void FindMethodsByName(Type type, string name)
    {
        BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic |
                             BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly;

        Console.WriteLine($"Поиск метода {name} в классе {type.Name}:");
        int found = 0;
        foreach (MethodInfo m in type.GetMethods(flags))
        {
            if (m.Name != name) continue;
            found++;

            string access = m.IsPublic ? "public" : m.IsPrivate ? "private" : m.IsFamily ? "protected" : "internal";
            if (m.IsStatic) access += " static";

            string parameters = "";
            foreach (ParameterInfo p in m.GetParameters())
            {
                if (parameters != "") parameters += ", ";
                parameters += $"{p.ParameterType.Name} {p.Name}";
            }

            Console.WriteLine($"  {found}. {access} {m.ReturnType.Name} {m.Name}({parameters})");
        }

        if (found == 0)
            Console.WriteLine("  Метод не найден");
        else
            Console.WriteLine($"  Всего найдено: {found}");
        Console.WriteLine();
    }

    private static void Main()
    {
        FindMethodsByName(typeof(Printer), "Print");
        FindMethodsByName(typeof(Printer), "Scan");
        FindMethodsByName(typeof(Printer), "Copy");
    }
}