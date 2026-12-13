using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading;

internal class Program
{
    private const int Limit = 2000000;
    private const int ThreadCount = 4;
    private static readonly List<int> AllPrimes = new List<int>();
    private static readonly object primesLock = new object();
    private static readonly int[] PartCounts = new int[ThreadCount];

    private static void Main()
    {
        Console.WriteLine($"Диапазон: 2..{Limit}, потоков: {ThreadCount}, " +
                          $"ядер: {Environment.ProcessorCount}\n");

        // Последовательный поиск
        Stopwatch sw = Stopwatch.StartNew();
        int singleCount = 0;
        for (int n = 2; n <= Limit; n++) if (IsPrime(n)) singleCount++;
        sw.Stop();
        long singleMs = sw.ElapsedMilliseconds;
        Console.WriteLine($"Последовательно: найдено {singleCount} простых, время {singleMs} мс");

        // Параллельный поиск: диапазон делится на равные части
        sw.Restart();
        Thread[] threads = new Thread[ThreadCount];
        int chunk = Limit / ThreadCount;
        for (int i = 0; i < ThreadCount; i++)
        {
            int index = i;
            int from = index * chunk + 1;
            int to = (index == ThreadCount - 1) ? Limit : (index + 1) * chunk;
            threads[i] = new Thread(() => FindPrimes(from, to, index)) { Name = $"Часть {index + 1}" };
            threads[i].Start();
        }
        foreach (Thread t in threads) t.Join();
        sw.Stop();
        long multiMs = sw.ElapsedMilliseconds;
        Console.WriteLine($"Параллельно:     найдено {AllPrimes.Count} простых, время {multiMs} мс");

        Console.WriteLine("\nРезультаты по частям диапазона:");
        int start = 1;
        for (int i = 0; i < ThreadCount; i++)
        {
            int end = (i == ThreadCount - 1) ? Limit : (i + 1) * chunk;
            Console.WriteLine($"  Часть {i + 1}: {start,8}..{end,-8} найдено {PartCounts[i]}");
            start = end + 1;
        }

        Console.WriteLine($"\nУскорение: {(double)singleMs / multiMs:F2} раза");
        Console.WriteLine($"Совпадение результатов: {singleCount == AllPrimes.Count}");
        AllPrimes.Sort();
        Console.WriteLine($"Первые 10 простых: {string.Join(", ", AllPrimes.GetRange(0, 10))}");
        Console.WriteLine($"Последнее простое: {AllPrimes[AllPrimes.Count - 1]}");
    }

    private static void FindPrimes(int from, int to, int index)
    {
        List<int> local = new List<int>();          // локальный список - блокировки не нужны
        for (int n = Math.Max(2, from); n <= to; n++)
            if (IsPrime(n)) local.Add(n);

        PartCounts[index] = local.Count;            // свой элемент массива
        lock (primesLock)
        {
            AllPrimes.AddRange(local);              // слияние под замком - один раз
        }
    }

    private static bool IsPrime(int n)
    {
        if (n < 2) return false;
        if (n % 2 == 0) return n == 2;
        for (int d = 3; (long)d * d <= n; d += 2)
            if (n % d == 0) return false;
        return true;
    }
}