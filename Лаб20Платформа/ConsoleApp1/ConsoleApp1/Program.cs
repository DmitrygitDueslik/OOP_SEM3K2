using System;
using System.Threading;
using System.Threading.Tasks;

internal class Program
{
    private static void Main()
    {
        Task lowPriorityTask = Task.Run(() =>
        {
            var oldPriority = Thread.CurrentThread.Priority;
            try
            {
                Thread.CurrentThread.Priority = ThreadPriority.Lowest;
                for (int i = 0; i < 5; i++)
                {
                    Console.WriteLine($"[Низкий приоритет] шаг {i}");
                    Thread.Sleep(200);
                }
            }
            finally
            {
                Thread.CurrentThread.Priority = oldPriority;
            }
        });

        Task highPriorityTask = Task.Run(() =>
        {
            var oldPriority = Thread.CurrentThread.Priority;
            try
            {
                Thread.CurrentThread.Priority = ThreadPriority.Highest;
                for (int i = 0; i < 5; i++)
                {
                    Console.WriteLine($"[ВЫСОКИЙ приоритет] шаг {i}");
                    Thread.Sleep(200);
                }
            }
            finally
            {
                Thread.CurrentThread.Priority = oldPriority;
            }
        });

        Task.WaitAll(lowPriorityTask, highPriorityTask);
        Console.WriteLine("Обе задачи выполнены.");
    }
}