using System;
using System.Diagnostics;
using System.Threading.Tasks;

internal class Stats
{
    public long Capitalized;
    public long WithDigits;
    public long Palindromes;
    public long TotalLength;

    public void Add(string word)
    {
        TotalLength += word.Length;
        if (char.IsUpper(word[0])) Capitalized++;
        foreach (char ch in word)
            if (char.IsDigit(ch)) { WithDigits++; break; }
        if (IsPalindrome(word)) Palindromes++;
    }

    public void Merge(Stats other)
    {
        Capitalized += other.Capitalized;
        WithDigits += other.WithDigits;
        Palindromes += other.Palindromes;
        TotalLength += other.TotalLength;
    }

    private static bool IsPalindrome(string w)
    {
        if (w.Length < 2) return false;
        for (int i = 0, j = w.Length - 1; i < j; i++, j--)
            if (char.ToLowerInvariant(w[i]) != char.ToLowerInvariant(w[j])) return false;
        return true;
    }
}

internal class Program
{
    private static void Main()
    {
        const int N = 1_000_000;
        string[] words = new string[N];
        for (int i = 0; i < N; i++)
        {
            if (i % 100 == 0) words[i] = "Топот";       // заглавная + палиндром
            else if (i % 100 == 1) words[i] = "abc123"; // содержит цифры
            else if (i % 100 == 2) words[i] = "Москва"; // заглавная
            else words[i] = (i % 2 == 0) ? "слово" : "текст";
        }
        Console.WriteLine($"Слов в тексте: {N:N0}\n");

        Stats seq = new Stats();
        Stopwatch sw = Stopwatch.StartNew();
        for (int i = 0; i < N; i++) seq.Add(words[i]);
        sw.Stop();
        long seqMs = sw.ElapsedMilliseconds;
        Console.WriteLine("--- Последовательно ---");
        Console.WriteLine($"Время: {seqMs} мс");

        Stats total = new Stats();
        object mergeLock = new object();
        sw.Restart();
        Parallel.ForEach(words,
            () => new Stats(),                              // localInit: свой аккумулятор
            (word, state, local) => { local.Add(word); return local; },   // body: без lock
            local => { lock (mergeLock) total.Merge(local); });           // localFinally
        sw.Stop();
        long parMs = sw.ElapsedMilliseconds;
        Console.WriteLine("--- Параллельно (локальные аккумуляторы) ---");
        Console.WriteLine($"Время: {parMs} мс");

        Console.WriteLine("\n--- Статистика ---");
        Console.WriteLine($"Начинаются с заглавной буквы: {total.Capitalized}");
        Console.WriteLine($"Содержат цифру:               {total.WithDigits}");
        Console.WriteLine($"Слова-палиндромы:             {total.Palindromes}");
        Console.WriteLine($"Общая длина всех слов:        {total.TotalLength}");

        bool equal = seq.Capitalized == total.Capitalized && seq.WithDigits == total.WithDigits
                  && seq.Palindromes == total.Palindromes && seq.TotalLength == total.TotalLength;
        Console.WriteLine($"Результаты совпадают: {equal}");
        Console.WriteLine($"Ускорение: {seqMs / (double)parMs:F2}x");
    }
}