using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;

public class Car
{
    public string Model { get; set; } = "";
    public int Year { get; set; }
    public double EngineVolume { get; set; }

    [JsonIgnore]
    public bool IsElectric { get; set; }

    public Car()
    { }

    public Car(string model, int year, double engineVolume, bool isElectric)
    {
        Model = model;
        Year = year;
        EngineVolume = engineVolume;
        IsElectric = isElectric;
    }

    public override string ToString() =>
        $"{Model,-16} {Year} двигатель: {EngineVolume} л электро: {IsElectric}";
}

internal class Program
{
    private static void Main()
    {
        string file = "cars.json";
        var options = new JsonSerializerOptions { WriteIndented = true };
        List<Car> cars;

        if (File.Exists(file))
        {
            string existingJson = File.ReadAllText(file);
            cars = JsonSerializer.Deserialize<List<Car>>(existingJson) ?? new List<Car>();
            Console.WriteLine("Файл найден. Загружены существующие машины.");
        }
        else
        {
            cars = new List<Car>
            {
                new Car("Toyota Camry", 2021, 2.5, false),
                new Car("Tesla Model 3", 2023, 0, true),
                new Car("Lada Vesta", 2020, 1.6, false),
                new Car("Nissan Leaf", 2022, 0, true)
            };
            Console.WriteLine("Файл не найден. Создан начальный список.");
        }

        Console.WriteLine("\nСписок ДО добавления:");
        foreach (Car car in cars)
            Console.WriteLine("  " + car);

        cars.Add(new Car("BMW X5", 2022, 3.0, false));
        cars.Add(new Car("Zeekr 001", 2024, 0, true));

        string json = JsonSerializer.Serialize(cars, options);
        File.WriteAllText(file, json);

        Console.WriteLine($"\nСодержимое файла {file} ПОСЛЕ добавления:");
        Console.WriteLine(json);

        List<Car>? loaded = JsonSerializer.Deserialize<List<Car>>(File.ReadAllText(file));

        Console.WriteLine("\nЗагруженный список из файла:");
        foreach (Car car in loaded!)
            Console.WriteLine("  " + car);
    }
}