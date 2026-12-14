// S.O.K. em C# — saude = iasOnline / totalIas * 100
using System;
class Program {
  static double saudeSistema(double a, double b) => a + b;
  static void Main() => Console.WriteLine($"S.O.K.: {saudeSistema(2, 3)}");
}
