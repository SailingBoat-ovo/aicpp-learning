# -*- coding: utf-8 -*-
# Java 进阶课程

lessons_java_advanced = [
    {
        "id": 20,
        "name": '泛型与集合进阶',
        "phase": '第6阶段：Java进阶',
        "steps": [
            {
                "concept": '泛型让类型安全且可复用：\n\n  class Box<T> { T value; }\n  List<String> list = new ArrayList<>();\n\n通配符：\n  ? extends T   上界（可读）\n  ? super T     下界（可写）\n\n泛型方法：static <T> T get(T[] arr, int i)',
                "example": 'import java.util.*;\n\npublic class Main {\n    static <T> void printAll(List<T> list) {\n        for (T x : list) System.out.print(x + " ");\n        System.out.println();\n    }\n    public static void main(String[] args) {\n        List<Integer> nums = Arrays.asList(1, 2, 3);\n        List<String> words = Arrays.asList("a", "b");\n        printAll(nums);\n        printAll(words);\n    }\n}',
                "exercise": {
                    "description": '编写泛型方法 <T> T first(List<T> list) 返回第一个元素。',
                    "template": 'import java.util.*;\n\npublic class Main {\n    static <T> T first(List<T> list) {\n        \n    }\n    public static void main(String[] args) {\n        System.out.println(first(Arrays.asList(7, 8, 9)));\n    }\n}',
                    "sample_input": '',
                    "sample_output": '7',
                },
            },
        ],
    },
    {
        "id": 21,
        "name": 'Lambda 与 Stream',
        "phase": '第6阶段：Java进阶',
        "steps": [
            {
                "concept": 'Lambda 表达式（Java 8+）：\n\n  (参数) -> 表达式\n  (a, b) -> a + b\n\n函数式接口：Consumer、Supplier、Function、Predicate\n\nStream API：\n  list.stream()\n      .filter(x -> x > 10)\n      .map(x -> x * 2)\n      .sorted()\n      .collect(Collectors.toList())\n\n还有 reduce、forEach、anyMatch、count。',
                "example": 'import java.util.*;\nimport java.util.stream.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        List<Integer> nums = Arrays.asList(5, 12, 8, 20, 3);\n        List<Integer> result = nums.stream()\n            .filter(x -> x > 5)\n            .map(x -> x * 2)\n            .sorted()\n            .collect(Collectors.toList());\n        System.out.println(result);\n        int sum = nums.stream().mapToInt(Integer::intValue).sum();\n        System.out.println(sum);\n    }\n}',
                "exercise": {
                    "description": '用 Stream 从 {1,2,3,4,5} 中过滤偶数，平方后输出列表。',
                    "template": 'import java.util.*;\nimport java.util.stream.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        List<Integer> nums = Arrays.asList(1,2,3,4,5);\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '[4, 16]',
                },
            },
        ],
    },
    {
        "id": 22,
        "name": '文件与IO',
        "phase": '第6阶段：Java进阶',
        "steps": [
            {
                "concept": 'Java IO 与 NIO：\n\n  BufferedReader br = new BufferedReader(new FileReader("a.txt"));\n  String line = br.readLine();\n\n  Files.readAllLines(Path.of("a.txt"));\n  Files.writeString(Path.of("b.txt"), "内容");\n\ntry-with-resources 自动关闭：\n  try (BufferedReader br = ...) { }',
                "example": 'import java.nio.file.*;\nimport java.util.*;\n\npublic class Main {\n    public static void main(String[] args) throws Exception {\n        Path p = Path.of("demo.txt");\n        Files.writeString(p, "第一行\\n第二行");\n        List<String> lines = Files.readAllLines(p);\n        System.out.println(lines.size());\n        System.out.println(lines.get(0));\n        Files.deleteIfExists(p);\n    }\n}',
                "exercise": {
                    "description": '用 Files.writeString 写入两行文本，再读回并输出行数。',
                    "template": 'import java.nio.file.*;\nimport java.util.*;\n\npublic class Main {\n    public static void main(String[] args) throws Exception {\n        Path p = Path.of("t.txt");\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '2',
                },
            },
        ],
    },
    {
        "id": 23,
        "name": '多线程基础',
        "phase": '第6阶段：Java进阶',
        "steps": [
            {
                "concept": '创建线程：\n\n  Thread t = new Thread(() -> { ... });\n  t.start();\n\n  ExecutorService pool = Executors.newFixedThreadPool(4);\n  pool.submit(task);\n\n同步：synchronized 关键字、ReentrantLock\n线程安全集合：ConcurrentHashMap、CopyOnWriteArrayList',
                "example": 'public class Main {\n    public static void main(String[] args) throws Exception {\n        Thread t = new Thread(() -> {\n            for (int i = 0; i < 3; i++) {\n                System.out.println("子线程:" + i);\n            }\n        });\n        t.start();\n        t.join();\n        System.out.println("主线程结束");\n    }\n}',
                "exercise": {
                    "description": '创建一个子线程，循环输出“子线程:0”“子线程:1”“子线程:2”；\n主线程调用 join() 等待子线程结束后，输出“主线程结束”。\n\n输出：\n子线程:0\n子线程:1\n子线程:2\n主线程结束',
                    "template": 'public class Main {\n    public static void main(String[] args) throws Exception {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '子线程:0\n子线程:1\n子线程:2\n主线程结束',
                },
            },
        ],
    },
    {
        "id": 24,
        "name": '常用算法 - 排序与查找',
        "phase": '第7阶段：算法与实战',
        "steps": [
            {
                "concept": '经典算法必须熟练掌握：\n\n  冒泡排序 O(n^2)\n  快速排序 O(n log n)\n  归并排序 O(n log n)\n  二分查找 O(log n)（要求有序）\n\n  Arrays.sort(arr);\n  Arrays.binarySearch(arr, key);',
                "example": 'import java.util.*;\n\npublic class Main {\n    static void quickSort(int[] a, int lo, int hi) {\n        if (lo >= hi) return;\n        int p = a[(lo + hi) / 2], i = lo, j = hi;\n        while (i <= j) {\n            while (a[i] < p) i++;\n            while (a[j] > p) j--;\n            if (i <= j) {\n                int t = a[i]; a[i] = a[j]; a[j] = t;\n                i++; j--;\n            }\n        }\n        quickSort(a, lo, j);\n        quickSort(a, i, hi);\n    }\n    public static void main(String[] args) {\n        int[] a = {5, 2, 9, 1, 7};\n        quickSort(a, 0, a.length - 1);\n        System.out.println(Arrays.toString(a));\n    }\n}',
                "exercise": {
                    "description": '实现二分查找，在有序数组 {1,3,5,7,9} 中查找 7，输出下标。',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        int[] a = {1, 3, 5, 7, 9};\n        int target = 7;\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '3',
                },
            },
        ],
    },
    {
        "id": 25,
        "name": '动态规划入门',
        "phase": '第7阶段：算法与实战',
        "steps": [
            {
                "concept": '动态规划三要素：\n\n  1. 状态定义：dp[i] 表示什么\n  2. 状态转移：dp[i] 从哪来\n  3. 初始条件\n\n经典题：斐波那契、爬楼梯、最大子数组和、0-1背包。',
                "example": 'public class Main {\n    static int fib(int n) {\n        if (n <= 2) return 1;\n        int a = 1, b = 1;\n        for (int i = 3; i <= n; i++) {\n            int c = a + b;\n            a = b;\n            b = c;\n        }\n        return b;\n    }\n    public static void main(String[] args) {\n        System.out.println(fib(10));\n    }\n}',
                "exercise": {
                    "description": '用 O(1) 空间求第 10 个斐波那契数（F(1)=1,F(2)=1）。',
                    "template": 'public class Main {\n    static int fib(int n) {\n        \n    }\n    public static void main(String[] args) {\n        System.out.println(fib(10));\n    }\n}',
                    "sample_input": '',
                    "sample_output": '55',
                },
            },
        ],
    },
]

PHASES_JAVA_ADVANCED = ['第6阶段：Java进阶', '第7阶段：算法与实战']
