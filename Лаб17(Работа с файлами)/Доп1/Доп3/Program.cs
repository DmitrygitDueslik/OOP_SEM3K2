using System;
using System.Collections.Generic;
using System.IO;

internal class Program
{
    // Делит файл на части размером partSize байт; возвращает имена частей
    private static List<string> Split(string file, int partSize)
    {
        List<string> parts = new List<string>();
        byte[] buffer = new byte[partSize];
        using (FileStream input = new FileStream(file, FileMode.Open, FileAccess.Read))
        {
            int number = 1;
            int read;
            while ((read = input.Read(buffer, 0, buffer.Length)) > 0)
            {
                string partName = $"{file}.part{number}";
                using (FileStream output = new FileStream(partName, FileMode.Create, FileAccess.Write))
                {
                    output.Write(buffer, 0, read);
                }
                Console.WriteLine($"  {partName}: {read} байт");
                parts.Add(partName);
                number++;
            }
        }
        return parts;
    }

    // Склеивает части в один файл
    private static void Merge(List<string> parts, string result)
    {
        using (FileStream output = new FileStream(result, FileMode.Create, FileAccess.Write))
        {
            foreach (string part in parts)
            {
                byte[] data = File.ReadAllBytes(part);
                output.Write(data, 0, data.Length);
            }
        }
    }

    // Побайтовое сравнение двух файлов
    private static bool AreEqual(string file1, string file2)
    {
        byte[] a = File.ReadAllBytes(file1);
        byte[] b = File.ReadAllBytes(file2);
        if (a.Length != b.Length) return false;
        for (int i = 0; i < a.Length; i++)
            if (a[i] != b[i]) return false;
        return true;
    }

    private static void Main()
    {
        byte[] data = new byte[2500];
        for (int i = 0; i < data.Length; i++)
            data[i] = (byte)(i % 256);
        File.WriteAllBytes("big.bin", data);
        Console.WriteLine($"Исходный файл big.bin: {new FileInfo("big.bin").Length} байт\n");

        Console.WriteLine("Разделение на части по 1000 байт:");
        List<string> parts = Split("big.bin", 1000);

        Merge(parts, "merged.bin");
        Console.WriteLine($"\nОбъединённый файл merged.bin: {new FileInfo("merged.bin").Length} байт");
        Console.WriteLine($"Файлы идентичны: {AreEqual("big.bin", "merged.bin")}");

        foreach (string p in parts) File.Delete(p);
        File.Delete("big.bin");
        File.Delete("merged.bin");
    }
}