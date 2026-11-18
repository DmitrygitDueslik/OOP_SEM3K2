using System;
using System.Reflection;

internal enum MaskType
{ Default, Email, Phone, Card }

[AttributeUsage(AttributeTargets.Property)]
internal class MaskAttribute : Attribute
{
    public int ShowFirst { get; set; } = 1;          // сколько символов показать в начале
    public int ShowLast { get; set; } = 0;           // сколько символов показать в конце
    public char MaskChar { get; set; } = '*';        // символ маскировки
    public MaskType Type { get; set; } = MaskType.Default; // готовый шаблон

    public string Apply(string value)
    {
        switch (Type)
        {
            case MaskType.Email:   // ivanov@mail.ru -> iv****@mail.ru
                int at = value.IndexOf('@');
                return at < 0 ? Hide(value, 2, 0) : Hide(value.Substring(0, at), 2, 0) + value.Substring(at);

            case MaskType.Phone:   // показать код и последние 2 цифры
                return Hide(value, 4, 2);

            case MaskType.Card:    // показать только последние 4 цифры
                return Hide(value, 0, 4);

            default:
                return Hide(value, ShowFirst, ShowLast);
        }
    }

    private string Hide(string s, int first, int last)
    {
        if (first + last >= s.Length) return s;
        return s.Substring(0, first) + new string(MaskChar, s.Length - first - last) + s.Substring(s.Length - last);
    }
}

internal class User
{
    [Mask(ShowFirst = 3)] public string Login { get; set; } = "";
    [Mask(Type = MaskType.Email)] public string Email { get; set; } = "";
    [Mask(Type = MaskType.Phone, MaskChar = '#')] public string Phone { get; set; } = "";
    [Mask(Type = MaskType.Card)] public string Card { get; set; } = "";
    public string City { get; set; } = ""; // без маски
}

internal class DataMasker
{
    // Возвращает копию объекта, в которой помеченные свойства замаскированы
    public static T Mask<T>(T source) where T : new()
    {
        T copy = new T();
        foreach (PropertyInfo p in typeof(T).GetProperties())
        {
            object? value = p.GetValue(source);
            MaskAttribute? mask = p.GetCustomAttribute<MaskAttribute>();
            if (mask != null && value is string text)
                value = mask.Apply(text);
            p.SetValue(copy, value);
        }
        return copy;
    }
}

internal class Program
{
    private static void Print(User u)
    {
        Console.WriteLine($"  Login: {u.Login}");
        Console.WriteLine($"  Email: {u.Email}");
        Console.WriteLine($"  Phone: {u.Phone}");
        Console.WriteLine($"  Card:  {u.Card}");
        Console.WriteLine($"  City:  {u.City}");
    }

    private static void Main()
    {
        User user = new User
        {
            Login = "ivanov_ivan",
            Email = "ivanov@mail.ru",
            Phone = "+375291234567",
            Card = "4276123456789012",
            City = "Минск"
        };

        Console.WriteLine("Исходный объект:");
        Print(user);

        User masked = DataMasker.Mask(user);
        Console.WriteLine("\nЗамаскированная копия:");
        Print(masked);

        Console.WriteLine($"\nИсходный объект не изменился: {user.Card}");
    }
}