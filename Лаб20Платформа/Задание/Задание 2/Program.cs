using System;
using System.Threading.Tasks;

Task<int> generate = Task.Run(() =>
{
    int value = Random.Shared.Next(1, 100);
    Console.WriteLine($"Задача 1: сгенерировано число {value}");
    return value;
});

Task<int> multiply = generate.ContinueWith(prev =>
{
    int result = prev.Result * 2;
    Console.WriteLine($"Задача 2: {prev.Result} * 2 = {result}");
    return result;
}, TaskContinuationOptions.OnlyOnRanToCompletion);

Task print = multiply.ContinueWith(prev =>
{
    Console.WriteLine($"Задача 3: итоговый результат = {prev.Result}");
}, TaskContinuationOptions.OnlyOnRanToCompletion);

print.Wait();

Console.WriteLine("\nКороткая запись цепочки:");
Task.Run(() => 5)
    .ContinueWith(t => t.Result * 2)
    .ContinueWith(t => t.Result + 10)
    .ContinueWith(t => Console.WriteLine($"  5 -> 10 -> {t.Result}"))
    .Wait();

Console.WriteLine("\nЦепочка с ошибкой:");
Task<int> bad = Task.Run<int>(() =>
{
    throw new InvalidOperationException("сбой генерации");
    return 1;
});
bad.ContinueWith(t => Console.WriteLine("  выполнится только при успехе"),
                 TaskContinuationOptions.OnlyOnRanToCompletion);
Task onError = bad.ContinueWith(
    t => Console.WriteLine($"  обработчик ошибки: {t.Exception!.InnerException!.Message}"),
    TaskContinuationOptions.OnlyOnFaulted);
onError.Wait();
Console.WriteLine($"  Состояние задачи-источника: {bad.Status}");