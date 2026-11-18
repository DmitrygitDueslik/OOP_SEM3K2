using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Xml.Serialization;

public enum SerializationFormat
{ Xml, Json }

public class Student
{
    public string Name { get; set; } = "";
    public int Age { get; set; }
    public double Grade { get; set; }

    public override string ToString() => $"{Name}, {Age} лет, балл {Grade}";
}

public class ValidationException : Exception
{
    public List<string> Errors { get; }

    public ValidationException(List<string> errors) : base($"Ошибок валидации: {errors.Count}")
    {
        Errors = errors;
    }
}

public class ValidatingSerializer<T>
{
    private class Rule
    {
        public string Name = "";
        public Predicate<T> Check = x => true;
        public string Message = "";
        public Action<T>? Fix;
    }

    private List<Rule> rules = new List<Rule>();

    public void AddRule(string ruleName, Predicate<T> rule, string errorMessage, Action<T>? fix = null)
    {
        rules.Add(new Rule { Name = ruleName, Check = rule, Message = errorMessage, Fix = fix });
    }

    private List<string> Validate(T obj)
    {
        List<string> errors = new List<string>();
        foreach (Rule r in rules)
            if (!r.Check(obj)) errors.Add($"{r.Name}: {r.Message}");
        return errors;
    }

    public void SaveWithValidation(T obj, string fileName, SerializationFormat format)
    {
        List<string> errors = Validate(obj);
        if (errors.Count > 0) throw new ValidationException(errors);

        if (format == SerializationFormat.Xml)
            using (FileStream fs = new FileStream(fileName, FileMode.Create))
                new XmlSerializer(typeof(T)).Serialize(fs, obj);
        else
            File.WriteAllText(fileName, JsonSerializer.Serialize(obj));
    }

    public T LoadWithValidation(string fileName, bool autoFix = false)
    {
        T obj;
        if (fileName.EndsWith(".xml"))
            using (FileStream fs = new FileStream(fileName, FileMode.Open))
                obj = (T)new XmlSerializer(typeof(T)).Deserialize(fs)!;
        else
            obj = JsonSerializer.Deserialize<T>(File.ReadAllText(fileName))!;

        if (autoFix)
            foreach (Rule r in rules)
                if (!r.Check(obj) && r.Fix != null) r.Fix(obj);

        List<string> errors = Validate(obj);
        if (errors.Count > 0) throw new ValidationException(errors);
        return obj;
    }
}

internal class Program
{
    private static void Main()
    {
        ValidatingSerializer<Student> serializer = new ValidatingSerializer<Student>();
        serializer.AddRule("Имя", s => s.Name.Length > 0, "имя не может быть пустым");
        serializer.AddRule("Возраст", s => s.Age >= 16 && s.Age <= 60, "возраст должен быть от 16 до 60",
                           s => s.Age = Math.Clamp(s.Age, 16, 60));
        serializer.AddRule("Балл", s => s.Grade >= 0 && s.Grade <= 10, "балл должен быть от 0 до 10",
                           s => s.Grade = Math.Clamp(s.Grade, 0, 10));

        Student good = new Student { Name = "Анна", Age = 19, Grade = 8.5 };
        serializer.SaveWithValidation(good, "good.json", SerializationFormat.Json);
        Console.WriteLine($"Сохранён и загружен: {serializer.LoadWithValidation("good.json")}");

        try
        {
            serializer.SaveWithValidation(new Student { Name = "", Age = 70, Grade = 5 }, "bad.xml", SerializationFormat.Xml);
        }
        catch (ValidationException ex)
        {
            Console.WriteLine($"\nСохранение отклонено. {ex.Message}");
            foreach (string e in ex.Errors) Console.WriteLine("  - " + e);
        }

        File.WriteAllText("edited.json", "{\"Name\":\"Борис\",\"Age\":12,\"Grade\":11.5}");
        try
        {
            serializer.LoadWithValidation("edited.json");
        }
        catch (ValidationException ex)
        {
            Console.WriteLine($"\nЗагрузка отклонена. {ex.Message}");
            foreach (string e in ex.Errors) Console.WriteLine("  - " + e);
        }

        Student fixedStudent = serializer.LoadWithValidation("edited.json", autoFix: true);
        Console.WriteLine($"\nС автоисправлением: {fixedStudent}");
    }
}