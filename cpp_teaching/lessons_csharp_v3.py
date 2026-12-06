# -*- coding: utf-8 -*-
# C# v3 课程

lessons_csharp_v3 = [
    {
        "id": 28,
        "name": 'LINQ高级：GroupBy与Join',
        "phase": '第8阶段：LINQ与实用技巧',
        "steps": [
            {
                "concept": 'LINQ 分组与连接。\n\n  var g = list.GroupBy(x => x.Key);\n  var j = from a in X join b in Y on a.K equals b.K select new{a,b};',
                "example": 'using System;\nusing System.Linq;\nusing System.Collections.Generic;\n\nclass Program\n{\n    static void Main()\n    {\n        var scores = new List<int>{80,90,70,95,60};\n        var g = scores.GroupBy(s => s >= 90 ? "优秀" : "其他");\n        foreach (var x in g) Console.WriteLine(x.Key + ":" + x.Count());\n    }\n}',
                "exercise": {
                    "description": '用 GroupBy 把成绩 {85, 95, 60, 92, 78} 按“及格(>=60) / 不及格”分组，输出及格的人数。\n\n输出：5',
                    "template": 'using System;\nusing System.Linq;\nusing System.Collections.Generic;\n\nclass Program\n{\n    static void Main()\n    {\n        var scores = new List<int>{85,95,60,92,78};\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '5',
                },
            },
        ],
    },
    {
        "id": 29,
        "name": 'record 与模式匹配',
        "phase": '第9阶段：泛型与数据结构',
        "steps": [
            {
                "concept": 'record 是专门用来表示“数据”的类型（C# 9+）：\n\n  record Point(int X, int Y);\n  var p1 = new Point(1, 2);\n  var p2 = p1 with { Y = 5 };     // 复制并修改部分属性\n  Console.WriteLine(p1 == new Point(1, 2));   // True：按值比较\n\nswitch 表达式 + 模式匹配让多分支判断更简洁：\n\n  string Grade(int s) => s switch\n  {\n      >= 90 => "A",      // 关系模式\n      >= 75 => "B",\n      >= 60 => "C",\n      _     => "D"       // 弃元：其他情况\n  };\n\n还可以按类型和属性匹配：obj is Point { X: 0 } 判断是否在 Y 轴上。',
                "example": 'using System;\n\nrecord Point(int X, int Y);\n\nclass Program\n{\n    static string Where(Point p) => p switch\n    {\n        { X: 0, Y: 0 } => "原点",\n        { X: 0 } => "在 Y 轴上",\n        { Y: 0 } => "在 X 轴上",\n        _ => "在象限内"\n    };\n\n    static void Main()\n    {\n        var p = new Point(0, 3);\n        Console.WriteLine(p);           // Point { X = 0, Y = 3 }\n        Console.WriteLine(Where(p));\n        Console.WriteLine(Where(p with { X = 2 }));\n    }\n}',
                "exercise": {
                    "description": '定义 record Student(string Name, int Score)。用 switch 表达式按分数评级：\n>=90 为 A，>=75 为 B，>=60 为 C，其余为 D。\n依次对 (小明, 95)、(小红, 72)、(小刚, 58) 输出“姓名:等级”。\n\n输出：\n小明:A\n小红:C\n小刚:D',
                    "template": 'using System;\n\n// 在这里定义 record Student\n\nclass Program\n{\n    static void Main()\n    {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '小明:A\n小红:C\n小刚:D',
                    "answer": 'using System;\n\nrecord Student(string Name, int Score);\n\nclass Program\n{\n    static string Grade(int s) => s switch\n    {\n        >= 90 => "A",\n        >= 75 => "B",\n        >= 60 => "C",\n        _ => "D"\n    };\n\n    static void Main()\n    {\n        var list = new[] { new Student("小明", 95), new Student("小红", 72), new Student("小刚", 58) };\n        foreach (var s in list)\n            Console.WriteLine($"{s.Name}:{Grade(s.Score)}");\n    }\n}',
                },
            },
        ],
    },
    {
        "id": 30,
        "name": '排序算法：快速排序',
        "phase": '第10阶段：高级算法',
        "steps": [
            {
                "concept": '快速排序：递归分治。选基准、分区、左右递归。\n\n平均 O(n log n)，最坏 O(n^2)。',
                "example": 'using System;\nusing System.Linq;\n\nclass Program\n{\n    static int[] QSort(int[] a)\n    {\n        if (a.Length <= 1) return a;\n        int p = a[0];\n        var l = a.Where(x => x < p).ToArray();\n        var r = a.Where(x => x > p).ToArray();\n        return QSort(l).Concat(new[]{p}).Concat(QSort(r)).ToArray();\n    }\n    static void Main()\n    {\n        int[] a = {5,2,9,1,7};\n        Console.WriteLine(string.Join(" ", QSort(a)));\n    }\n}',
                "exercise": {
                    "description": '实现快速排序：先读入 n，再逐行读入 n 个整数，排序后升序输出（空格分隔）。\n\n输入：\n5\n5\n2\n9\n1\n7\n输出：1 2 5 7 9',
                    "template": 'using System;\nusing System.Linq;\n\nclass Program\n{\n    static void Main()\n    {\n        int n = int.Parse(Console.ReadLine());\n        \n    }\n}',
                    "sample_input": '5\n5\n2\n9\n1\n7',
                    "sample_output": '1 2 5 7 9',
                },
            },
        ],
    },
]

PHASES_CSHARP_V3 = ['第8阶段：LINQ与实用技巧', '第9阶段：泛型与数据结构', '第10阶段：高级算法', '第11阶段：异步与多线程', '第12阶段：设计模式与工程实践', '第13阶段：大型综合项目']
