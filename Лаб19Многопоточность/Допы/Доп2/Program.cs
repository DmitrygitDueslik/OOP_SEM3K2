using System;
using System.Collections.Generic;
using System.Threading;

internal class WorkItem
{
    public string Name = "";
    public Func<long> Work = () => 0;
}

internal class WorkerPool
{
    private readonly object queueLock = new object();
    private readonly Queue<WorkItem> queue = new Queue<WorkItem>();
    private readonly List<Thread> workers = new List<Thread>();
    private bool shutdown = false;

    private readonly object resultsLock = new object();
    private readonly List<string> results = new List<string>();

    public WorkerPool(int workerCount)
    {
        for (int i = 0; i < workerCount; i++)
        {
            Thread t = new Thread(WorkerLoop) { Name = $"Рабочий {i + 1}" };
            workers.Add(t);
            t.Start();
        }
    }

    public void Enqueue(WorkItem item)
    {
        lock (queueLock)
        {
            queue.Enqueue(item);
            Monitor.Pulse(queueLock);            // будим один свободный поток
        }
    }

    private void WorkerLoop()
    {
        while (true)
        {
            WorkItem item;
            lock (queueLock)
            {
                while (queue.Count == 0 && !shutdown)
                    Monitor.Wait(queueLock);     // спим, пока нет задач
                if (queue.Count == 0 && shutdown) return;
                item = queue.Dequeue();
            }

            long result = item.Work();           // работа выполняется ВНЕ замка
            lock (resultsLock)
            {
                results.Add($"{item.Name} = {result}");
                Console.WriteLine($"  [{Thread.CurrentThread.Name}] выполнено: " +
                                  $"{item.Name} = {result}");
            }
        }
    }

    public void WaitAll()
    {
        lock (queueLock)
        {
            shutdown = true;                     // сигнал завершения
            Monitor.PulseAll(queueLock);         // будим всех спящих
        }
        foreach (Thread t in workers) t.Join();
    }

    public List<string> Results => results;
}

internal class Program
{
    private static void Main()
    {
        WorkerPool pool = new WorkerPool(3);
        Console.WriteLine("Пул из 3 рабочих потоков создан. Отправляем задачи:\n");

        pool.Enqueue(new WorkItem { Name = "Факториал 12", Work = () => Factorial(12) });
        pool.Enqueue(new WorkItem { Name = "Факториал 15", Work = () => Factorial(15) });
        pool.Enqueue(new WorkItem { Name = "Сумма 1..1000000", Work = () => Sum(1000000) });
        pool.Enqueue(new WorkItem { Name = "Простые до 100000", Work = () => CountPrimes(100000) });
        pool.Enqueue(new WorkItem { Name = "Сумма квадратов 1..1000", Work = () => SumSquares(1000) });
        pool.Enqueue(new WorkItem { Name = "Простые до 200000", Work = () => CountPrimes(200000) });

        pool.WaitAll();                          // ждём выполнения всех задач

        Console.WriteLine($"\nВсе задачи выполнены, всего: {pool.Results.Count}");
        List<string> sorted = new List<string>(pool.Results);
        sorted.Sort();
        Console.WriteLine("\nИтоговые результаты (по алфавиту):");
        foreach (string s in sorted) Console.WriteLine("  " + s);
    }

    private static long Factorial(int n)
    { long r = 1; for (int i = 2; i <= n; i++) r *= i; return r; }

    private static long Sum(int n)
    { long r = 0; for (int i = 1; i <= n; i++) r += i; return r; }

    private static long SumSquares(int n)
    { long r = 0; for (int i = 1; i <= n; i++) r += (long)i * i; return r; }

    private static long CountPrimes(int limit)
    {
        int count = 0;
        for (int n = 2; n <= limit; n++) if (IsPrime(n)) count++;
        return count;
    }

    private static bool IsPrime(int n)
    {
        if (n < 2) return false;
        for (int d = 2; (long)d * d <= n; d++) if (n % d == 0) return false;
        return true;
    }
}