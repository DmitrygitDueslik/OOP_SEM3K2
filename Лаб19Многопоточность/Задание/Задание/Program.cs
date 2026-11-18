using System;
using System.IO;
using System.Threading;

internal class Program
{
    private static readonly object fileLock = new object();
    private const string FileName = "data.txt";
    private static volatile bool writingFinished = false;

    private static void Main()
    {
        File.WriteAllText(FileName, "");

        Thread writer = new Thread(WriteLines) { Name = "Писатель" };
        Thread reader = new Thread(ReadLines) { Name = "Читатель" };

        writer.Start();
        reader.Start();
        writer.Join();
        reader.Join();

        string[] all = File.ReadAllLines(FileName);
        Console.WriteLine("\nИтоговое содержимое файла:");
        foreach (string line in all) Console.WriteLine("  " + line);
        Console.WriteLine($"\nВсего строк в файле: {all.Length}");
    }

    private static void WriteLines()
    {
        for (int i = 1; i <= 10; i++)
        {
            lock (fileLock)
            {
                File.AppendAllText(FileName,
                    $"Строка {i} от потока {Thread.CurrentThread.Name}{Environment.NewLine}");
                Console.WriteLine($"[{Thread.CurrentThread.Name}] записана строка {i}");
            }
            Thread.Sleep(100);
        }
        writingFinished = true;
        Console.WriteLine($"[{Thread.CurrentThread.Name}] завершил запись");
    }

    private static void ReadLines()
    {
        int previousCount = 0;
        while (true)
        {
            lock (fileLock)
            {
                string[] lines = File.ReadAllLines(FileName);
                if (lines.Length > previousCount)
                {
                    Console.WriteLine($"[{Thread.CurrentThread.Name}] прочитано строк: {lines.Length}, " +
                                      $"последняя: \"{lines[lines.Length - 1]}\"");
                    previousCount = lines.Length;
                }
                else if (writingFinished)
                {
                    break;
                }
            }
            Thread.Sleep(150);
        }
        Console.WriteLine($"[{Thread.CurrentThread.Name}] завершил чтение");
    }
}