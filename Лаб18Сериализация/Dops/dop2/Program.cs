using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Xml.Serialization;

public class Product
{
    public string Name { get; set; } = "";
    public decimal Price { get; set; }
}

public class FormatConverter<T>
{
    public List<string> ErrorLog { get; } = new List<string>();

    private T Load(string file)
    {
        if (Path.GetExtension(file) == ".xml")
        {
            using (FileStream fs = new FileStream(file, FileMode.Open))
                return (T)new XmlSerializer(typeof(T)).Deserialize(fs)!;
        }
        return JsonSerializer.Deserialize<T>(File.ReadAllText(file))!;
    }

    private void Save(T obj, string file)
    {
        if (Path.GetExtension(file) == ".xml")
        {
            using (FileStream fs = new FileStream(file, FileMode.Create))
                new XmlSerializer(typeof(T)).Serialize(fs, obj);
        }
        else
        {
            File.WriteAllText(file, JsonSerializer.Serialize(obj));
        }
    }

    public void Convert(string inputFile, string outputFile)
    {
        Save(Load(inputFile), outputFile);
    }

    public void ConvertAll(string[] inputFiles, string outputFormat)
    {
        for (int i = 0; i < inputFiles.Length; i++)
        {
            string input = inputFiles[i];
            string output = Path.ChangeExtension(input, outputFormat);
            try
            {
                Convert(input, output);
            }
            catch (Exception ex)
            {
                ErrorLog.Add($"{input}: {ex.GetType().Name}");
            }
            int done = i + 1;
            string bar = new string('#', done * 10 / inputFiles.Length).PadRight(10, '-');
            Console.WriteLine($"  [{bar}] {done}/{inputFiles.Length}  {input} -> {output}");
        }
    }
}

internal class Program
{
    private static void Main()
    {
        FormatConverter<Product> converter = new FormatConverter<Product>();

        File.WriteAllText("p1.json", JsonSerializer.Serialize(new Product { Name = "Чай", Price = 150 }));
        File.WriteAllText("p2.json", JsonSerializer.Serialize(new Product { Name = "Кофе", Price = 420 }));
        File.WriteAllText("p3.json", "{ это не JSON }");

        Console.WriteLine("Конвертация одного файла p1.json -> p1.xml:");
        converter.Convert("p1.json", "p1.xml");
        Console.WriteLine(File.ReadAllText("p1.xml"));

        Console.WriteLine("\nПакетная конвертация в XML:");
        converter.ConvertAll(new[] { "p1.json", "p2.json", "p3.json" }, "xml");

        Console.WriteLine("\nЖурнал ошибок:");
        foreach (string error in converter.ErrorLog)
            Console.WriteLine("  " + error);

        Console.WriteLine("\nОбратно p2.xml -> p2_back.json:");
        converter.Convert("p2.xml", "p2_back.json");
        Console.WriteLine("  " + File.ReadAllText("p2_back.json"));
    }
}