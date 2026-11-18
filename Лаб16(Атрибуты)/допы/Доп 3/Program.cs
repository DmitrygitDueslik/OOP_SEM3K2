using System;
using System.Reflection;

// Ѕазовый атрибут форматировани€: у каждого наследника свой метод Format
[AttributeUsage(AttributeTargets.Property)]
internal abstract class FormatAttribute : Attribute
{
    public abstract string Format(object value);
}

internal class PhoneFormatAttribute : FormatAttribute
{
    // 375291234567 -> +375 (29) 123-45-67
    public override string Format(object value)
    {
        string d = value.ToString() ?? "";
        if (d.Length != 12) return d;
        return $"+{d.Substring(0, 3)} ({d.Substring(3, 2)}) {d.Substring(5, 3)}-{d.Substring(8, 2)}-{d.Substring(10, 2)}";
    }
}

internal class DateFormatAttribute : FormatAttribute
{
    public string Pattern { get; }

    public DateFormatAttribute(string pattern)
    { Pattern = pattern; }

    public override string Format(object value) => ((DateTime)value).ToString(Pattern);
}

internal class CurrencyFormatAttribute : FormatAttribute
{
    public string Currency { get; }

    public CurrencyFormatAttribute(string currency)
    { Currency = currency; }

    public override string Format(object value) => $"{value:N2} {Currency}";
}

internal class UpperCaseAttribute : FormatAttribute
{
    public override string Format(object value) => value.ToString()!.ToUpper();
}

internal class LowerCaseAttribute : FormatAttribute
{
    public override string Format(object value) => value.ToString()!.ToLower();
}

internal class Contact
{
    [UpperCase] public string Surname { get; set; } = "";
    public string Name { get; set; } = "";
    [LowerCase] public string Email { get; set; } = "";
    [PhoneFormat] public string Phone { get; set; } = "";
    [DateFormat("dd.MM.yyyy")] public DateTime BirthDate { get; set; }
    [CurrencyFormat("руб.")] public decimal Salary { get; set; }
}

internal class ObjectFormatter
{
    public static void Print(object obj)
    {
        foreach (PropertyInfo p in obj.GetType().GetProperties())
        {
            object? value = p.GetValue(obj);
            // GetCustomAttribute<FormatAttribute> находит любой атрибут-наследник
            FormatAttribute? format = p.GetCustomAttribute<FormatAttribute>();
            string text = (format != null && value != null) ? format.Format(value) : value?.ToString() ?? "";
            string mark = format != null ? $"[{format.GetType().Name.Replace("Attribute", "")}]" : "";
            Console.WriteLine($"  {p.Name,-10} {text,-24} {mark}");
        }
    }
}

internal class Program
{
    private static void Main()
    {
        Contact contact = new Contact
        {
            Surname = "ѕетрова",
            Name = "јнна",
            Email = "Anna.Petrova@Mail.RU",
            Phone = "375291234567",
            BirthDate = new DateTime(2003, 5, 17),
            Salary = 1850.5m
        };

        Console.WriteLine(" онтакт с форматированием по атрибутам:");
        ObjectFormatter.Print(contact);
    }
}