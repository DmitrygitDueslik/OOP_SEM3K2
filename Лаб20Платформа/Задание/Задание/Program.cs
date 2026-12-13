using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading;
using System.Threading.Tasks;

internal class FileItem
{
    public string Name = "";
    public int SizeKb;
}

internal class Program
{
    private static void Main()
    {
        List<FileItem> files = new List<FileItem>();
        for (int i = 1; i <= 20; i++)
            files.Add(new FileItem { Name = $"file{i:D2}.txt", SizeKb = 100 + i * 10 });

        Console.WriteLine($"Файлов: {files.Count}, ядер: {Environment.ProcessorCount}");
        Console.WriteLine("Обработка каждого файла занимает 100 мс\n");

        int processed = 0;
        long totalKb = 0;

        Stopwatch sw = Stopwatch.StartNew();
        Parallel.ForEach(files, file =>
        {
            Thread.Sleep(100);
            Interlocked.Increment(ref processed);
            Interlocked.Add(ref totalKb, file.SizeKb);
            Console.WriteLine($"  [поток {Thread.CurrentThread.ManagedThreadId}] " +
                      $"{file.Name} обработан ({file.SizeKb} КБ)");
        });
        sw.Stop();
        long defaultMs = sw.ElapsedMilliseconds;

        Console.WriteLine($"\nОбработано файлов: {processed}");
        Console.WriteLine($"Суммарный объём: {totalKb} КБ");
        Console.WriteLine($"Общее время: {defaultMs} мс");

        processed = 0;
        totalKb = 0;
        ParallelOptions options = new ParallelOptions { MaxDegreeOfParallelism = 4 };
        sw.Restart();
        Parallel.ForEach(files, options, file =>
        {
            Thread.Sleep(100);
            Interlocked.Increment(ref processed);
            Interlocked.Add(ref totalKb, file.SizeKb);
        });
        sw.Stop();
        long limitedMs = sw.ElapsedMilliseconds;

        Console.WriteLine("\n--- Сравнение режимов ---");
        Console.WriteLine($"Последовательно было бы:        {files.Count * 100} мс");
        Console.WriteLine($"Parallel.ForEach (по умолчанию): {defaultMs} мс");
        Console.WriteLine($"Parallel.ForEach (максимум 4):   {limitedMs} мс");
        Console.WriteLine($"Ускорение: {files.Count * 100 / (double)defaultMs:F2}x");
    }
}