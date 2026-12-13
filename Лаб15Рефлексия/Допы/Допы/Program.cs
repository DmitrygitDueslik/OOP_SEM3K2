using System;
using System.Reflection;

internal class Animal
{
    protected string species = "животное";
    public string Name { get; set; } = "";

    public virtual void Speak()
    { }
}

internal class Dog : Animal, IComparable<Dog>, ICloneable
{
    private int age;
    public static int Count = 0;
    public string Breed { get; set; } = "";

    public Dog()
    { }

    public Dog(string name, int age)
    { Name = name; this.age = age; }

    public override void Speak() => Console.WriteLine("Гав!");

    public int CompareTo(Dog? other) => age.CompareTo(other?.age ?? 0);

    public object Clone() => MemberwiseClone();

    private void Sleep(int hours)
    { }
}

internal class Program
{
    private const BindingFlags All = BindingFlags.Public | BindingFlags.NonPublic |
                             BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly;

    private static string TypeName(Type t)
    {
        if (!t.IsGenericType) return t.Name;
        string args = "";
        foreach (Type a in t.GetGenericArguments())
        {
            args += (args == "" ? "" : ", ") + TypeName(a);
        }
        return t.Name.Split('`')[0] + "<" + args + ">";
    }

    private static string Access(FieldInfo f) =>
        f.IsPublic ? "public" : f.IsPrivate ? "private" : f.IsFamily ? "protected" : "internal";

    private static string Access(MethodBase m) =>
        m.IsPublic ? "public" : m.IsPrivate ? "private" : m.IsFamily ? "protected" : "internal";

    private static string Params(MethodBase m)
    {
        string s = "";
        foreach (ParameterInfo p in m.GetParameters())
            s += (s == "" ? "" : ", ") + $"{TypeName(p.ParameterType)} {p.Name}";
        return s;
    }

    private static void PrintTypeInfo(Type type)
    {
        Console.WriteLine($"Тип: {type.Name}");
        Console.WriteLine($"Пространство имён: {type.Namespace ?? "(глобальное)"}");
        Console.WriteLine($"Базовый класс: {type.BaseType?.Name}");

        Console.WriteLine("Интерфейсы:");
        foreach (Type i in type.GetInterfaces())
            Console.WriteLine($"  {TypeName(i)}");

        Console.WriteLine("Поля:");
        foreach (FieldInfo f in type.GetFields(All))
        {
            if (f.Name.StartsWith("<")) continue; // скрытые поля автосвойств
            Console.WriteLine($"  {Access(f)}{(f.IsStatic ? " static" : "")} {TypeName(f.FieldType)} {f.Name}");
        }

        Console.WriteLine("Свойства:");
        foreach (PropertyInfo p in type.GetProperties(All))
            Console.WriteLine($"  {TypeName(p.PropertyType)} {p.Name}");

        Console.WriteLine("Методы:");
        foreach (MethodInfo m in type.GetMethods(All))
        {
            if (m.IsSpecialName) continue; // get_/set_ свойств
            Console.WriteLine($"  {Access(m)} {TypeName(m.ReturnType)} {m.Name}({Params(m)})");
        }

        Console.WriteLine("Конструкторы:");
        foreach (ConstructorInfo c in type.GetConstructors(All))
            Console.WriteLine($"  {Access(c)} {type.Name}({Params(c)})");
    }

    private static void Main()
    {
        PrintTypeInfo(typeof(Dog));
        Console.WriteLine();
        PrintTypeInfo(typeof(Animal));
    }
}