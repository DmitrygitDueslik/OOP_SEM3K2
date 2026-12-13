using System;
using System.IO;

internal class Program
{
    private static void Main()
    {
        DateTime today = DateTime.Now;

        string root = "Events";
        string dayFolder = Path.Combine(root, today.Year.ToString(), today.Month.ToString("00"),
            today.Day.ToString("00"));

        Directory.CreateDirectory(dayFolder);
        Console.WriteLine($"Создана папка: {dayFolder}");

        string eventFile = Path.Combine(dayFolder, "event.txt");

        File.WriteAllText(eventFile, $"{today:dd.MM.yyyy}: Сдача лабораторной работы №17");

        Console.WriteLine($"Создан файл:   {eventFile}");

        Console.WriteLine($"Содержимое:    {File.ReadAllText(eventFile)}");

        string folder = "Photos";
        if (Directory.Exists(folder))
        { Directory.Delete(folder, true); }

        Directory.CreateDirectory(folder);
        File.WriteAllText(Path.Combine(folder, "sea.jpg"), "фото 1");
        File.WriteAllText(Path.Combine(folder, "mountain.jpg"), "фото 2");
        File.WriteAllText(Path.Combine(folder, "notes.txt"), "заметки");

        string date = today.ToString("yyyy-MM-dd");

        string[] files = Directory.GetFiles(folder);
        Array.Sort(files);
        foreach (string file in files)
        {
            string name = Path.GetFileNameWithoutExtension(file); // sea
            string ext = Path.GetExtension(file);                 // .jpg
            string newPath = Path.Combine(folder, $"{name}_{date}{ext}");
            File.Move(file, newPath);
            Console.WriteLine($"{Path.GetFileName(file),-15} -> {Path.GetFileName(newPath)}");
        }
        Console.WriteLine("\nФайлы в папке после переименования:");
        string[] result = Directory.GetFiles(folder);
        Array.Sort(result);
        foreach (string file in result)
            Console.WriteLine($"  {Path.GetFileName(file)}");
    }
}