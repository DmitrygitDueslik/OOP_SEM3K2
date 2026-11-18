using System;
using System.IO;

internal class Program
{
    private static void PrintFolder(string folder)
    {
        string[] files = Directory.GetFiles(folder);
        Array.Sort(files);
        string names = "";
        foreach (string f in files)
            names += (names == "" ? "" : ", ") + Path.GetFileName(f);
        Console.WriteLine($"  {folder}: {names}");
    }

    private static void Sync(string source, string target, bool deleteExtra)
    {
        string[] sourceFiles = Directory.GetFiles(source);
        Array.Sort(sourceFiles);
        foreach (string file in sourceFiles)
        {
            string name = Path.GetFileName(file);
            string dest = Path.Combine(target, name);
            if (!File.Exists(dest))
            {
                File.Copy(file, dest);
                Console.WriteLine($"  скопирован: {name}");
            }
        }

        if (deleteExtra)
        {
            string[] targetFiles = Directory.GetFiles(target);
            Array.Sort(targetFiles);
            foreach (string file in targetFiles)
            {
                string name = Path.GetFileName(file);
                if (!File.Exists(Path.Combine(source, name)))
                {
                    File.Delete(file);
                    Console.WriteLine($"  удалён:     {name}");
                }
            }
        }
    }

    private static void Main()
    {
        // Готовим две папки
        foreach (string dir in new[] { "Source", "Target" })
        {
            if (Directory.Exists(dir)) Directory.Delete(dir, true);
            Directory.CreateDirectory(dir);
        }
        File.WriteAllText(Path.Combine("Source", "a.txt"), "A");
        File.WriteAllText(Path.Combine("Source", "b.txt"), "B");
        File.WriteAllText(Path.Combine("Source", "c.txt"), "C");
        File.WriteAllText(Path.Combine("Target", "a.txt"), "A");
        File.WriteAllText(Path.Combine("Target", "old.txt"), "старый файл");

        Console.WriteLine("До синхронизации:");
        PrintFolder("Source");
        PrintFolder("Target");

        Console.WriteLine("\nСинхронизация (без удаления):");
        Sync("Source", "Target", false);
        PrintFolder("Target");

        Console.WriteLine("\nСинхронизация с удалением лишних:");
        Sync("Source", "Target", true);
        PrintFolder("Target");
    }
}