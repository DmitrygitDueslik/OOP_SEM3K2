using System.Collections.Generic;
using System.IO;

internal class Program
{
    private static void Analyze(string inputFile, string reportFile)
    {
        try
        {
            string text = File.ReadAllText(inputFile);

            int ru = 0, en = 0, digits = 0, punct = 0, spaces = 0;
            SortedDictionary<char, int> freq = new SortedDictionary<char, int>();

            foreach (char c in text)
            {
                char low = char.ToLower(c);
                if (low >= 'а' && low <= 'я' || low == 'ё') ru++;
                else if (low >= 'a' && low <= 'z') en++;
                else if (char.IsDigit(c)) digits++;
                else if (char.IsPunctuation(c)) punct++;
                else if (c == ' ') spaces++;

                if (char.IsLetterOrDigit(c))
                {
                    freq.TryGetValue(low, out int n);
                    freq[low] = n + 1;
                }
            }

            string[] words = text.Split(new[] { ' ', '\n', '\r', '.', ',', '!', '?' }, StringSplitOptions.RemoveEmptyEntries);
            string longest = words[0], shortest = words[0];
            foreach (string w in words)
            {
                if (w.Length > longest.Length) longest = w;
                if (w.Length < shortest.Length) shortest = w;
            }

            // Формируем отчёт и записываем его в файл
            using (StreamWriter report = new StreamWriter(reportFile))
            {
                report.WriteLine($"Отчёт по файлу {inputFile}");
                report.WriteLine($"Символов всего:  {text.Length}");
                report.WriteLine($"Русских букв:    {ru}");
                report.WriteLine($"Латинских букв:  {en}");
                report.WriteLine($"Цифр:            {digits}");
                report.WriteLine($"Знаков препин.:  {punct}");
                report.WriteLine($"Пробелов:        {spaces}");
                report.WriteLine($"Слов:            {words.Length}");
                report.WriteLine($"Строк:           {File.ReadAllLines(inputFile).Length}");
                report.WriteLine($"Самое длинное слово:  {longest} ({longest.Length})");
                report.WriteLine($"Самое короткое слово: {shortest} ({shortest.Length})");
                report.Write("Частота букв и цифр:");
                foreach (KeyValuePair<char, int> pair in freq)
                    report.Write($" {pair.Key}={pair.Value}");
                report.WriteLine();
            }
            Console.WriteLine($"Отчёт сохранён в {reportFile}:\n");
            Console.WriteLine(File.ReadAllText(reportFile));
        }
        catch (FileNotFoundException)
        {
            Console.WriteLine($"Ошибка: файл {inputFile} не найден\n");
        }
        catch (UnauthorizedAccessException)
        {
            Console.WriteLine($"Ошибка: нет прав доступа к файлу {inputFile}\n");
        }
        catch (IOException ex)
        {
            Console.WriteLine($"Ошибка ввода-вывода: {ex.Message}\n");
        }
    }

    private static void Main()
    {
        // \n - перевод строки; задан явно, чтобы файл был одинаковым на любой системе
        File.WriteAllText("input.txt",
            "C# 12 вышел в 2023 году.\nФайлы читаются классом File, а потоки - StreamReader!");

        Analyze("input.txt", "report.txt");
        Analyze("missing.txt", "report2.txt");
    }
}