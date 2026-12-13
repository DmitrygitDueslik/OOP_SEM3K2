using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading.Tasks;

internal class Program
{
    private static async IAsyncEnumerable<long> FibonacciAsync(int count, int delayMs)
    {
        long a = 0, b = 1;
        for (int i = 0; i < count; i++)
        {
            await Task.Delay(delayMs);      // пауза между числами, поток свободен
            yield return a;                 // отдаём очередное число
            long next = a + b;
            a = b;
            b = next;
        }
    }

    private static async Task<List<long>> CollectAsync(string name, int count, int delayMs)
    {
        Console.WriteLine($"  {name}: старт, будет {count} чисел");
        Stopwatch sw = Stopwatch.StartNew();
        List<long> result = new List<long>();
        await foreach (long value in FibonacciAsync(count, delayMs))
            result.Add(value);
        sw.Stop();
        Console.WriteLine($"  {name}: готово за {sw.ElapsedMilliseconds} мс");
        return result;
    }

    private static long Sum(List<long> numbers)
    {
        long total = 0;
        foreach (long n in numbers) total += n;
        return total;
    }

    private static async Task Main()
    {
        Console.WriteLine("Задание 1. Первые 10 чисел Фибоначчи с задержкой 100 мс:");
        List<long> first = new List<long>();
        await foreach (long value in FibonacciAsync(10, 100))
        {
            first.Add(value);
            Console.Write(value + " ");
        }
        Console.WriteLine();
        Console.WriteLine($"Сумма: {Sum(first)}\n");

        Stopwatch total = Stopwatch.StartNew();
        Task<List<long>> genA = CollectAsync("Генератор A (N=12)", 12, 100);
        Task<List<long>> genB = CollectAsync("Генератор B (N=18)", 18, 100);
        List<long>[] results = await Task.WhenAll(genA, genB);   // ждём обе
        total.Stop();

        Console.WriteLine();
        Console.WriteLine($"Генератор A: {string.Join(", ", results[0])}");
        Console.WriteLine($"  количество: {results[0].Count}, сумма: {Sum(results[0])}, " +
                          $"последнее: {results[0][results[0].Count - 1]}");
        Console.WriteLine($"Генератор B: {string.Join(", ", results[1])}");
        Console.WriteLine($"  количество: {results[1].Count}, сумма: {Sum(results[1])}, " +
                          $"последнее: {results[1][results[1].Count - 1]}");

        Console.WriteLine($"\nОбщее время параллельного запуска: {total.ElapsedMilliseconds} мс");
        Console.WriteLine($"Последовательный запуск занял бы: ~{(12 + 18) * 100} мс");
    }
}