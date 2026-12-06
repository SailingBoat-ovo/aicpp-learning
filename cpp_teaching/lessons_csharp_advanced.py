# -*- coding: utf-8 -*-
# C# 进阶课程

lessons_csharp_advanced = [
    {
        "id": 20,
        "name": 'Dictionary 与 HashSet',
        "phase": '第7阶段：C#进阶与竞赛',
        "steps": [
            {
                "concept": 'Dictionary<TKey, TValue> 是键值对集合，按键快速查找（平均 O(1)）。\n\n  var dict = new Dictionary<string, int>();\n  dict["apple"] = 3;              // 添加或修改\n  dict.ContainsKey("apple");       // 是否存在某个键\n  dict.TryGetValue("pear", out int n);  // 安全读取\n  foreach (var kv in dict) Console.WriteLine($"{kv.Key}:{kv.Value}");\n\nHashSet<T> 是不重复元素的集合：\n  var set = new HashSet<int> {1, 2, 2, 3};   // 自动去重，只剩 1 2 3\n  set.Contains(2);   set.UnionWith(other);   set.IntersectWith(other);\n\n注意：直接用 dict[key] 读取不存在的键会抛出 KeyNotFoundException。',
                "example": 'using System;\nusing System.Collections.Generic;\n\nclass Program\n{\n    static void Main()\n    {\n        var ages = new Dictionary<string, int> { ["小明"] = 18, ["小红"] = 17 };\n        ages["小刚"] = 19;\n        if (ages.TryGetValue("小红", out int a))\n            Console.WriteLine($"小红 {a} 岁");\n\n        var seen = new HashSet<int>();\n        foreach (var x in new[] { 3, 1, 3, 2, 1 })\n            if (!seen.Add(x)) Console.WriteLine($"重复：{x}");\n    }\n}',
                "exercise": {
                    "description": '统计句子 "apple banana apple cherry banana apple" 中每个单词出现的次数，按单词字母顺序输出“单词:次数”，每行一个。\n\n输出：\napple:3\nbanana:2\ncherry:1\n\n提示：先 Split(\' \')，用 Dictionary 计数，再对 Keys 排序',
                    "template": 'using System;\nusing System.Collections.Generic;\nusing System.Linq;\n\nclass Program\n{\n    static void Main()\n    {\n        string text = "apple banana apple cherry banana apple";\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": 'apple:3\nbanana:2\ncherry:1',
                    "answer": 'using System;\nusing System.Collections.Generic;\nusing System.Linq;\n\nclass Program\n{\n    static void Main()\n    {\n        string text = "apple banana apple cherry banana apple";\n        var count = new Dictionary<string, int>();\n        foreach (var w in text.Split(\' \'))\n            count[w] = count.TryGetValue(w, out int c) ? c + 1 : 1;\n        foreach (var key in count.Keys.OrderBy(k => k, StringComparer.Ordinal))\n            Console.WriteLine($"{key}:{count[key]}");\n    }\n}',
                },
            },
        ],
    },
    {
        "id": 21,
        "name": '异步编程 async / await',
        "phase": '第7阶段：C#进阶与竞赛',
        "steps": [
            {
                "concept": '异步编程避免耗时操作阻塞界面。\n\n  static async Task<int> Get() { ... }\n  int n = await Get();\n\n需要 using System.Threading.Tasks;',
                "example": 'using System;\nusing System.Threading.Tasks;\n\nclass Program\n{\n    static async Task Main()\n    {\n        int r = await GetResult();\n        Console.WriteLine(r);\n    }\n    static async Task<int> GetResult()\n    {\n        await Task.Delay(100);\n        return 42;\n    }\n}',
                "exercise": {
                    "description": '编写 async Task<int> 方法返回 42，在 Main 中 await 并输出。',
                    "template": 'using System;\nusing System.Threading.Tasks;\n\nclass Program\n{\n    static async Task Main()\n    {\n        \n    }\n    static async Task<int> GetResult()\n    {\n        return 42;\n    }\n}',
                    "sample_input": '',
                    "sample_output": '42',
                },
            },
        ],
    },
]

PHASES_CSHARP_ADVANCED = ['第7阶段：C#进阶与竞赛']
