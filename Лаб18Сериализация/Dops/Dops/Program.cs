using System;
using System.IO;
using System.Text.Json;
using System.Xml.Serialization;

public enum Format
{ Auto, Xml, Json, Binary }

public class Person
{
    public string Name { get; set; } = "";
    public int Age { get; set; }

    public override string ToString() => $"{Name}, {Age} лет";
}

public class UniversalSerializer<T>
{
    private static Format Detect(string fileName, Format format)
    {
        if (format != Format.Auto) return format;
        switch (Path.GetExtension(fileName).ToLower())
        {
            case ".xml": return Format.Xml;
            case ".json": return Format.Json;
            case ".dat": return Format.Binary;
            default: throw new NotSupportedException($"Неизвестное расширение файла: {fileName}");
        }
    }

    public void Save(T obj, string fileName, Format format = Format.Auto)
    {
        switch (Detect(fileName, format))
        {
            case Format.Xml:
                using (FileStream fs = new FileStream(fileName, FileMode.Create))
                    new XmlSerializer(typeof(T)).Serialize(fs, obj);
                break;

            case Format.Json:
                File.WriteAllText(fileName, JsonSerializer.Serialize(obj));
                break;

            case Format.Binary:
                File.WriteAllBytes(fileName, JsonSerializer.SerializeToUtf8Bytes(obj));
                break;
        }
    }

    public T Load(string fileName, Format format = Format.Auto)
    {
        switch (Detect(fileName, format))
        {
            case Format.Xml:
                using (FileStream fs = new FileStream(fileName, FileMode.Open))
                    return (T)new XmlSerializer(typeof(T)).Deserialize(fs)!;

            case Format.Json:
                return JsonSerializer.Deserialize<T>(File.ReadAllText(fileName))!;

            default:
                return JsonSerializer.Deserialize<T>(File.ReadAllBytes(fileName))!;
        }
    }
}

internal class Program
{
    private static void Main()
    {
        UniversalSerializer<Person> serializer = new UniversalSerializer<Person>();
        Person person = new Person { Name = "Анна", Age = 20 };
        Console.WriteLine($"Исходный объект: {person}\n");

        foreach (string file in new[] { "person.xml", "person.json", "person.dat" })
        {
            serializer.Save(person, file);
            Person loaded = serializer.Load(file);
            Console.WriteLine($"{file,-12} сохранён и загружен: {loaded}");
        }

        serializer.Save(person, "person.txt", Format.Json);
        Console.WriteLine($"person.txt   (формат Json указан явно): {serializer.Load("person.txt", Format.Json)}");

        try
        {
            serializer.Save(person, "person.abc");
        }
        catch (NotSupportedException ex)
        {
            Console.WriteLine($"\nОшибка: {ex.Message}");
        }
    }
}