using System;
using System.Diagnostics;
using System.Threading;

internal class Program
{
    private static readonly object consoleLock = new object();
    private static readonly int[] Numbers = { 30, 32, 34, 36, 38, 40 };
    private static readonly long[] Results = new long[Numbers.Length];

    private static void Main()
    {
        Console.WriteLine($"Логических ядер процессора: {Environment.ProcessorCount}\n");

        Stopwatch sw = Stopwatch.StartNew();
        for (int i = 0; i < Numbers.Length; i++) Results[i] = Fib(Numbers[i]);
        sw.Stop();
        long sequentialMs = sw.ElapsedMilliseconds;
        Console.WriteLine($"Последовательно: {sequentialMs} мс");

        Array.Clear(Results);
        sw.Restart();
        Thread[] threads = new Thread[Numbers.Length];
        for (int i = 0; i < Numbers.Length; i++)
        {
            int index = i;
            threads[i] = new Thread(() =>
            {
                long value = Fib(Numbers[index]);
                Results[index] = value;
                lock (consoleLock)
                {
                    Console.WriteLine($"  Поток {Thread.CurrentThread.ManagedThreadId}: " +
                                      $"F({Numbers[index]}) = {value}");
                }
            });
            threads[i].Name = $"Fib-{Numbers[index]}";
            threads[i].Start();
        }
        foreach (Thread t in threads) t.Join();
        sw.Stop();
        long parallelMs = sw.ElapsedMilliseconds;

        Console.WriteLine($"\nПараллельно:     {parallelMs} мс");
        Console.WriteLine($"Ускорение:       {(double)sequentialMs / parallelMs:F2} раза");

        Console.WriteLine("\nРезультаты по порядку:");
        for (int i = 0; i < Numbers.Length; i++)
            Console.WriteLine($"  F({Numbers[i]}) = {Results[i]}");
    }

    private static long Fib(int n) => n < 2 ? n : Fib(n - 1) + Fib(n - 2);
}