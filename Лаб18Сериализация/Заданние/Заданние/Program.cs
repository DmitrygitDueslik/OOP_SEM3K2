using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Xml.Serialization;

public class Car
{
    public string Model { get; set; } = "";
    public int Year { get; set; }
    public double EngineVolume { get; set; }

    [XmlIgnore]                          // Задание 2: это свойство не попадёт в XML
    public bool IsElectric { get; set; }

    public Car()
    { }                     // пустой конструктор обязателен для XmlSerializer

    public Car(string model, int year, double engineVolume, bool isElectric)
    {
        Model = model;
        Year = year;
        EngineVolume = engineVolume;
        IsElectric = isElectric;
    }

    public override string ToString() =>
        $"{Model,-16} {Year}  двигатель: {EngineVolume} л  электро: {IsElectric}";
}

internal class Program
{
    private static void Main()
    {
        List<Car> cars = new List<Car>
        {
            new Car("Toyota Camry", 2021, 2.5, false),
            new Car("Tesla Model 3", 2023, 0, true),
            new Car("Lada Vesta", 2020, 1.6, false),
            new Car("Nissan Leaf", 2022, 0, true)
        };

        Console.WriteLine("Исходный список:");
        foreach (Car car in cars) Console.WriteLine("  " + car);

        string file = "cars.xml";
        XmlSerializer serializer = new XmlSerializer(typeof(List<Car>));

        using (FileStream fs = new FileStream(file, FileMode.Create))
        {
            serializer.Serialize(fs, cars);
        }

        string xml = File.ReadAllText(file);
        Console.WriteLine($"\nСодержимое файла {file}:");
        Console.WriteLine(xml);

        List<Car>? loaded;
        using (FileStream fs = new FileStream(file, FileMode.Open))
        {
            loaded = (List<Car>?)serializer.Deserialize(fs);
        }
        Console.WriteLine("\nЗагруженный список:");
        foreach (Car car in loaded!) Console.WriteLine("  " + car);

        Console.WriteLine("\nПроверка [XmlIgnore]:");
        Console.WriteLine($"  В XML есть слово IsElectric: {xml.Contains("IsElectric")}");
        for (int i = 0; i < cars.Count; i++)
        {
            Console.WriteLine($"  {cars[i].Model,-14}: было {cars[i].IsElectric,-5} -> после загрузки {loaded[i].IsElectric}");
        }
    }
}