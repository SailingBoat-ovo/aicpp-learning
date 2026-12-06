# -*- coding: utf-8 -*-
# C# 基础课程

lessons_csharp = [
    {
        "id": 0,
        "name": '第一个C#程序 - Hello World',
        "phase": '第1阶段：C#基础入门',
        "steps": [
            {
                "concept": '每个 C# 程序都必须有一个 Main 方法作为入口点。\n\n  using System;\n  class Program {\n      static void Main(string[] args) {\n          Console.WriteLine("Hello, World!");\n      }\n  }\n\n  Console.WriteLine 输出并换行，Console.Write 不换行\n  用 dotnet run 或 Visual Studio 运行',
                "example": 'using System;\n\nclass Program\n{\n    static void Main(string[] args)\n    {\n        Console.WriteLine("Hello, World!");\n        Console.Write("不换行");\n        Console.WriteLine("换行");\n    }\n}',
                "exercise": {
                    "description": '输出 Hello, World!',
                    "template": 'using System;\n\nclass Program\n{\n    static void Main(string[] args)\n    {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": 'Hello, World!',
                },
            },
        ],
    },
    {
        "id": 1,
        "name": '变量与数据类型',
        "phase": '第1阶段：C#基础入门',
        "steps": [
            {
                "concept": 'C# 是强类型语言，变量必须先声明类型。\n\n  int 整数  double 小数  float 单精度  decimal 高精度\n  char 字符  bool 布尔  string 字符串\n\n  var 可自动推断类型（C# 3.0+）\n  const 常量  readonly 只读字段\n\n  值类型 vs 引用类型：int/struct 是值类型，class/string 是引用类型',
                "example": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        int age = 18;\n        double price = 99.5;\n        char grade = \'A\';\n        bool ok = true;\n        string name = "小明";\n        var score = 95;\n        const double PI = 3.14;\n        Console.WriteLine(name + " " + age);\n        Console.WriteLine($"价格 {price}, 等级 {grade}");\n        Console.WriteLine(score + PI);\n    }\n}',
                "exercise": {
                    "description": '声明 int 变量 score 为 100，输出它。',
                    "template": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '100',
                },
            },
        ],
    },
    {
        "id": 2,
        "name": '输入输出与运算符',
        "phase": '第1阶段：C#基础入门',
        "steps": [
            {
                "concept": '输入：Console.ReadLine() 读入字符串，需用 int.Parse() 转换。\n\n字符串插值：$"文本{变量}"\n\n运算符：+ - * / %  ++ --  == != > <  && || !  ?:\n注意整数除法 5/2==2，要小数需 5.0/2',
                "example": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        int a = int.Parse(Console.ReadLine());\n        int b = int.Parse(Console.ReadLine());\n        Console.WriteLine($"和={a + b}");\n        Console.WriteLine($"积={a * b}");\n        Console.WriteLine($"精确除={(double)a / b}");\n    }\n}',
                "exercise": {
                    "description": '读入两个整数 a、b（各占一行），输出和。\n输入 10 和 5，期望 15。',
                    "template": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        \n    }\n}',
                    "sample_input": '10\n5',
                    "sample_output": '15',
                },
            },
        ],
    },
    {
        "id": 3,
        "name": '条件判断与 switch',
        "phase": '第2阶段：控制流程',
        "steps": [
            {
                "concept": 'if / else if / else：\n\n  if (score >= 90) { }\n  else if (score >= 60) { }\n  else { }\n\nswitch（C# 8+ 支持表达式）：\n\n  switch (day) {\n      case 1: ...; break;\n      default: ...; break;\n  }\n  var r = day switch { 1 => "周一", _ => "其他" };',
                "example": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        int score = 85;\n        if (score >= 90) { Console.WriteLine("优秀"); }\n        else if (score >= 60) { Console.WriteLine("及格"); }\n        else { Console.WriteLine("不及格"); }\n        int day = 3;\n        var name = day switch\n        {\n            1 => "周一",\n            3 => "周三",\n            _ => "其他"\n        };\n        Console.WriteLine(name);\n    }\n}',
                "exercise": {
                    "description": '判断 85 分：>=90 优秀，>=60 及格，否则不及格。',
                    "template": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        int score = 85;\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '及格',
                },
            },
        ],
    },
    {
        "id": 4,
        "name": '循环',
        "phase": '第2阶段：控制流程',
        "steps": [
            {
                "concept": '循环：\n\n  for (int i = 0; i < 5; i++) { }\n  while (cond) { }\n  do { } while (cond);\n\n  foreach (var x in arr) { }\n\n  break / continue / goto\n\n  注意：foreach 中不能修改集合。',
                "example": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        for (int i = 1; i <= 5; i++)\n            Console.Write(i + " ");\n        Console.WriteLine();\n        int[] arr = { 3, 1, 4 };\n        foreach (var x in arr)\n            Console.Write(x + " ");\n        Console.WriteLine();\n        int sum = 0;\n        for (int i = 1; i <= 100; i++) sum += i;\n        Console.WriteLine(sum);\n    }\n}',
                "exercise": {
                    "description": '用 for 循环输出 1 到 5（空格分隔）。',
                    "template": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '1 2 3 4 5',
                },
            },
        ],
    },
    {
        "id": 5,
        "name": '数组与集合',
        "phase": '第3阶段：方法与数据',
        "steps": [
            {
                "concept": '数组：\n\n  int[] a = new int[5];\n  int[] b = { 1, 2, 3 };\n  a.Length\n  int[,] m = new int[3, 4];        // 多维\n  int[][] j = new int[3][];        // 交错\n\n集合（System.Collections.Generic）：\n  List<int> list = new List<int>();\n  list.Add(1); list.Count; list[0];\n  Dictionary<string,int> d = new();\n  d["a"] = 1; d.ContainsKey("a");',
                "example": 'using System;\nusing System.Collections.Generic;\n\nclass Program\n{\n    static void Main()\n    {\n        int[] a = { 5, 2, 8 };\n        System.Array.Sort(a);\n        Console.WriteLine(string.Join(",", a));\n        var list = new List<int> { 1, 2 };\n        list.Add(3);\n        Console.WriteLine(list.Count);\n        var d = new Dictionary<string, int>();\n        d["a"] = 1;\n        Console.WriteLine(d["a"]);\n    }\n}',
                "exercise": {
                    "description": '定义数组 {5,2,8}，排序后输出，再输出元素个数。',
                    "template": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '2,5,8\n3',
                },
            },
        ],
    },
    {
        "id": 6,
        "name": '方法与参数',
        "phase": '第3阶段：方法与数据',
        "steps": [
            {
                "concept": '方法定义：\n\n  static int Add(int a, int b) { return a + b; }\n\n  可选参数：static void F(int x = 1) {}\n  命名参数：F(x: 5);\n  params：static int Sum(params int[] nums) {}\n  ref / out：\n    static void Inc(ref int x) { x++; }\n    static bool TryGet(out int v) { v = 1; return true; }\n\n  方法重载：同名不同参数列表',
                "example": 'using System;\n\nclass Program\n{\n    static int Add(int a, int b) => a + b;\n    static int Add(int a, int b, int c) => a + b + c;\n    static int Sum(params int[] nums)\n    {\n        int s = 0;\n        foreach (var n in nums) s += n;\n        return s;\n    }\n    static void Inc(ref int x) { x++; }\n    static void Main()\n    {\n        Console.WriteLine(Add(1, 2));\n        Console.WriteLine(Add(1, 2, 3));\n        Console.WriteLine(Sum(1, 2, 3, 4));\n        int n = 5;\n        Inc(ref n);\n        Console.WriteLine(n);\n    }\n}',
                "exercise": {
                    "description": '写方法 Max(int a, int b) 返回较大值，输出 Max(3, 7)。',
                    "template": 'using System;\n\nclass Program\n{\n    static int Max(int a, int b)\n    {\n        \n    }\n    static void Main()\n    {\n        Console.WriteLine(Max(3, 7));\n    }\n}',
                    "sample_input": '',
                    "sample_output": '7',
                },
            },
        ],
    },
    {
        "id": 7,
        "name": '类与对象',
        "phase": '第4阶段：面向对象',
        "steps": [
            {
                "concept": '类与对象：\n\n  class Person {\n      public string Name { get; set; }        // 自动属性\n      private int age;\n      public int Age {                        // 完整属性\n          get { return age; }\n          set { if (value > 0) age = value; }\n      }\n      public Person(string name) { Name = name; }\n      public void Say() { Console.WriteLine(Name); }\n  }\n\n  构造函数、this、静态成员 static',
                "example": 'using System;\n\nclass Person\n{\n    public string Name { get; set; }\n    private int age;\n    public int Age\n    {\n        get => age;\n        set { if (value > 0) age = value; }\n    }\n    public Person(string name, int a) { Name = name; Age = a; }\n    public void Introduce()\n    {\n        Console.WriteLine($"我叫{Name}，今年{Age}岁");\n    }\n}\n\nclass Program\n{\n    static void Main()\n    {\n        var p = new Person("小明", 18);\n        p.Introduce();\n    }\n}',
                "exercise": {
                    "description": '定义类 Dog，属性 Name，方法 Bark() 输出 "XXX在叫"。',
                    "template": 'using System;\n\nclass Dog\n{\n    public string Name { get; set; }\n    public Dog(string n) { Name = n; }\n    public void Bark()\n    {\n        \n    }\n}\n\nclass Program\n{\n    static void Main()\n    {\n        new Dog("旺财").Bark();\n    }\n}',
                    "sample_input": '',
                    "sample_output": '旺财在叫',
                },
            },
        ],
    },
    {
        "id": 8,
        "name": '继承与多态',
        "phase": '第4阶段：面向对象',
        "steps": [
            {
                "concept": '继承：\n\n  class Animal {\n      public virtual void Speak() { Console.WriteLine("..."); }\n  }\n  class Dog : Animal {\n      public override void Speak() { Console.WriteLine("汪"); }\n  }\n\n  virtual / override  重写\n  abstract           抽象成员，必须重写\n  sealed            禁止继承\n  base              访问父类\n\n多态：父类引用指向子类对象',
                "example": 'using System;\n\nabstract class Shape\n{\n    public abstract double Area();\n}\n\nclass Rect : Shape\n{\n    public double W, H;\n    public Rect(double w, double h) { W = w; H = h; }\n    public override double Area() => W * H;\n}\n\nclass Circle : Shape\n{\n    public double R;\n    public Circle(double r) { R = r; }\n    public override double Area() => 3.14 * R * R;\n}\n\nclass Program\n{\n    static void Main()\n    {\n        Shape[] ss = { new Rect(2, 3), new Circle(1) };\n        foreach (var s in ss) Console.WriteLine(s.Area());\n    }\n}',
                "exercise": {
                    "description": '父类 Animal 有 virtual 方法 Speak()，子类 Dog 重写输出 "汪"。',
                    "template": 'using System;\n\nclass Animal\n{\n    public virtual void Speak() { System.Console.WriteLine("..."); }\n}\n\nclass Dog : Animal\n{\n    \n}\n\nclass Program\n{\n    static void Main() { new Dog().Speak(); }\n}',
                    "sample_input": '',
                    "sample_output": '汪',
                },
            },
        ],
    },
    {
        "id": 9,
        "name": '接口与泛型',
        "phase": '第4阶段：面向对象',
        "steps": [
            {
                "concept": '接口：\n\n  interface IShape { double Area(); }\n  class Rect : IShape { public double Area() => 0; }\n\n泛型：\n  class Box<T> { public T Value; }\n  T Max<T>(T a, T b) where T : IComparable<T> => ...;\n\n  约束：where T : class / struct / new() / 基类 / 接口',
                "example": 'using System;\n\ninterface IShape { double Area(); }\n\nclass Rect : IShape\n{\n    public double W, H;\n    public Rect(double w, double h) { W = w; H = h; }\n    public double Area() => W * H;\n}\n\nclass Box<T>\n{\n    public T Value;\n    public Box(T v) { Value = v; }\n}\n\nclass Program\n{\n    static T Max<T>(T a, T b) where T : IComparable<T>\n        => a.CompareTo(b) > 0 ? a : b;\n\n    static void Main()\n    {\n        IShape s = new Rect(2, 3);\n        Console.WriteLine(s.Area());\n        var b = new Box<string>("hi");\n        Console.WriteLine(b.Value);\n        Console.WriteLine(Max(3, 7));\n    }\n}',
                "exercise": {
                    "description": '定义泛型类 Pair<T1,T2> 存两个值，实例化 Pair<int,string> 存 (1,"a")。',
                    "template": 'using System;\n\nclass Pair<T1, T2>\n{\n    public T1 First;\n    public T2 Second;\n    public Pair(T1 a, T2 b) { First = a; Second = b; }\n}\n\nclass Program\n{\n    static void Main()\n    {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '1 a',
                },
            },
        ],
    },
    {
        "id": 10,
        "name": '异常处理',
        "phase": '第5阶段：进阶特性',
        "steps": [
            {
                "concept": '异常处理：\n\n  try { int x = int.Parse("abc"); }\n  catch (FormatException e) { }\n  catch (Exception e) { }\n  finally { }\n\n  throw new ArgumentException("消息");\n  using 语句自动释放资源',
                "example": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        try\n        {\n            int n = int.Parse("abc");\n            Console.WriteLine(n);\n        }\n        catch (FormatException)\n        {\n            Console.WriteLine("格式错误");\n        }\n        finally\n        {\n            Console.WriteLine("结束");\n        }\n    }\n}',
                "exercise": {
                    "description": '用 try/catch 捕获 int.Parse("abc") 的格式异常，输出 "格式错误"。',
                    "template": 'using System;\n\nclass Program\n{\n    static void Main()\n    {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '格式错误',
                },
            },
        ],
    },
    {
        "id": 11,
        "name": 'LINQ 基础',
        "phase": '第5阶段：进阶特性',
        "steps": [
            {
                "concept": 'LINQ（语言集成查询）用于集合操作：\n\n  using System.Linq;\n\n  // 查询语法\n  var r = from x in list where x > 5 select x;\n\n  // 方法语法\n  list.Where(x => x > 5).Select(x => x * 2).OrderBy(x => x);\n\n  常用：Where Select OrderBy GroupBy Join Sum Count Any All First',
                "example": 'using System;\nusing System.Linq;\nusing System.Collections.Generic;\n\nclass Program\n{\n    static void Main()\n    {\n        var nums = new List<int> { 5, 1, 8, 3, 9 };\n        var even = from x in nums where x % 2 == 0 select x;\n        foreach (var x in even) Console.WriteLine(x);\n        var doubled = nums.Where(x => x > 3).Select(x => x * 2).OrderBy(x => x);\n        foreach (var x in doubled) Console.WriteLine(x);\n        Console.WriteLine(nums.Sum());\n    }\n}',
                "exercise": {
                    "description": '用 LINQ 从 {7,2,9,4,6} 过滤大于 4 的数并升序输出。',
                    "template": 'using System;\nusing System.Linq;\nusing System.Collections.Generic;\n\nclass Program\n{\n    static void Main()\n    {\n        var nums = new List<int> { 7, 2, 9, 4, 6 };\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '6\n7\n9',
                },
            },
        ],
    },
]

PHASES_CSHARP = ['第1阶段：C#基础入门', '第2阶段：控制流程', '第3阶段：方法与数据', '第4阶段：面向对象', '第5阶段：进阶特性']
