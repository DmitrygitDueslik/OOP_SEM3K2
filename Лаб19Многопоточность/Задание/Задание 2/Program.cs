using System;
using System.Threading;

internal class Program
{
    private static readonly object locker = new object();
    private const int Limit = 10;
    private static int number = 1;
    private static int turn = 0;

    private static void Main()
    {
        Thread first = new Thread(() => PrintNumbers(0, "Поток A"));
        Thread second = new Thread(() => PrintNumbers(1, "Поток B"));

        first.Start();
        second.Start();
        first.Join();
        second.Join();

        Console.WriteLine("\nОба потока завершили работу.");
    }

    private static void PrintNumbers(int myTurn, string name)
    {
        while (true)
        {
            lock (locker)
            {
                while (turn != myTurn && number <= Limit)
                    Monitor.Wait(locker);

                if (number > Limit)
                {
                    Monitor.PulseAll(locker);
                    return;
                }

                Console.WriteLine($"{name}: {number}");
                number++;
                turn = 1 - turn;
                Monitor.PulseAll(locker);
            }
            Thread.Sleep(100);
        }
    }
}