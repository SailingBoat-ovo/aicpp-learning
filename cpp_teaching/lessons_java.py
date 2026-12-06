# -*- coding: utf-8 -*-
# Java 基础课程

lessons_java = [
    {
        "id": 0,
        "name": '第一个Java程序 - Hello World',
        "phase": '第1阶段：Java基础入门',
        "steps": [
            {
                "concept": 'Java 程序以 class 为基本单位，入口是 public static void main(String[] args)。\n\n  文件名必须与 public class 名完全一致（如 Main.java）。\n  System.out.println() 输出并换行；System.out.print() 不换行。\n\n编译运行：\n  javac Main.java\n  java Main',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, World!");\n    }\n}',
                "exercise": {
                    "description": '输出 Hello, World!',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": 'Hello, World!',
                },
            },
            {
                "concept": 'println 与 print 的区别，以及转义字符。\n\n  \\n 换行   \\t 制表   \\" 双引号   \\\\ 反斜杠\n\n注意：Java 的字符串必须用双引号，字符用单引号。',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        System.out.print("第一行\\n");\n        System.out.println("第二行");\n        System.out.println("制表符:\\t缩进");\n    }\n}',
                "exercise": {
                    "description": '分两行输出：\n第一行：I love Java\n第二行：Hello World',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": 'I love Java\nHello World',
                },
            },
        ],
    },
    {
        "id": 1,
        "name": '变量与数据类型',
        "phase": '第1阶段：Java基础入门',
        "steps": [
            {
                "concept": 'Java 是强类型语言，变量必须先声明类型。\n\n八种基本类型：\n  byte(1) short(2) int(4) long(8)\n  float(4) double(8)\n  char(2) boolean(1)\n\n引用类型：String、数组、对象。\n\n  int age = 18;\n  double price = 99.5;\n  String name = "小明";\n  boolean ok = true;\n\nlong 字面量要加 L，float 要加 f。',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        int age = 18;\n        double price = 99.5;\n        char grade = \'A\';\n        boolean pass = true;\n        String name = "小明";\n        long big = 123456789L;\n        float f = 3.14f;\n        System.out.println("年龄：" + age);\n        System.out.println("姓名：" + name);\n        System.out.println("通过：" + pass);\n    }\n}',
                "exercise": {
                    "description": '声明 int 变量 score 赋值为 100，然后输出它。',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '100',
                },
            },
            {
                "concept": '类型转换：\n\n  自动转换（小 -> 大）：byte -> short -> int -> long -> float -> double\n  强制转换（大 -> 小）：(int) 3.99 => 3（截断，不四舍五入）\n\n字符串转数字：Integer.parseInt("123")、Double.parseDouble("3.14")\n数字转字符串：String.valueOf(123) 或 "" + 123',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        double d = 3.99;\n        int i = (int) d;\n        System.out.println(i);\n        int n = Integer.parseInt("42");\n        System.out.println(n + 8);\n        System.out.println("值:" + 3.5);\n    }\n}',
                "exercise": {
                    "description": '把 double 变量 3.99 强制转换为 int 并输出。',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        double d = 3.99;\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '3',
                },
            },
        ],
    },
    {
        "id": 2,
        "name": '输入输出与运算符',
        "phase": '第1阶段：Java基础入门',
        "steps": [
            {
                "concept": '读取键盘输入需要 Scanner：\n\n  import java.util.Scanner;\n  Scanner sc = new Scanner(System.in);\n  int a = sc.nextInt();\n  String s = sc.nextLine();\n  double d = sc.nextDouble();\n\n注意：nextInt() 不消耗换行符，后面紧跟 nextLine() 可能读到空串。',
                "example": 'import java.util.Scanner;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        int a = sc.nextInt();\n        int b = sc.nextInt();\n        System.out.println(a + b);\n        System.out.println(a * b);\n    }\n}',
                "exercise": {
                    "description": '读入两个整数 a 和 b（空格分隔），第一行输出和，第二行输出积。\n输入：10 5',
                    "template": 'import java.util.Scanner;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        \n    }\n}',
                    "sample_input": '10 5',
                    "sample_output": '15\n50',
                },
            },
            {
                "concept": '运算符：\n\n  算术：+ - * / %\n  注意整数除法：5 / 2 == 2\n  自增自减：i++ / ++i\n  比较：== != > < >= <=\n  逻辑：&& || !\n  三元：条件 ? a : b\n\n字符串比较内容必须用 equals()，不能用 ==。',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        int a = 5, b = 2;\n        System.out.println(a / b);\n        System.out.println(a % b);\n        System.out.println((double) a / b);\n        String s1 = "abc";\n        String s2 = new String("abc");\n        System.out.println(s1.equals(s2));\n        System.out.println(a > b ? "大" : "小");\n    }\n}',
                "exercise": {
                    "description": '输出 5 除以 2 的精确小数结果（2.5）。',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        int a = 5, b = 2;\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '2.5',
                },
            },
        ],
    },
    {
        "id": 3,
        "name": '条件判断',
        "phase": '第2阶段：控制流程',
        "steps": [
            {
                "concept": 'if / else if / else：\n\n  if (条件) { ... }\n  else if (条件) { ... }\n  else { ... }\n\nswitch 语句（Java 14+ 支持箭头语法）：\n\n  switch (x) {\n      case 1 -> System.out.println("一");\n      default -> System.out.println("其他");\n  }',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        int score = 85;\n        if (score >= 90) {\n            System.out.println("优秀");\n        } else if (score >= 60) {\n            System.out.println("及格");\n        } else {\n            System.out.println("不及格");\n        }\n        int day = 3;\n        switch (day) {\n            case 1 -> System.out.println("周一");\n            case 3 -> System.out.println("周三");\n            default -> System.out.println("其他");\n        }\n    }\n}',
                "exercise": {
                    "description": '输入一个整数成绩，>=90 输出优秀，>=60 输出及格，否则输出不及格。\n输入：85',
                    "template": 'import java.util.Scanner;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        int score = sc.nextInt();\n        \n    }\n}',
                    "sample_input": '85',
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
                "concept": '三种循环：\n\n  for (初始化; 条件; 更新) { }\n  while (条件) { }\n  do { } while (条件);   // 至少执行一次\n\n增强 for（遍历数组/集合）：\n  for (int x : arr) { }\n\nbreak 跳出整个循环，continue 跳过本次。',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        for (int i = 1; i <= 5; i++) {\n            System.out.print(i + " ");\n        }\n        System.out.println();\n        int[] arr = {3, 1, 4};\n        for (int x : arr) {\n            System.out.print(x + " ");\n        }\n        System.out.println();\n        int n = 0;\n        while (n < 3) {\n            n++;\n        }\n        System.out.println("n=" + n);\n    }\n}',
                "exercise": {
                    "description": '用循环输出 1 到 5，每个数字后面跟一个空格。',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '1 2 3 4 5',
                },
            },
            {
                "concept": '嵌套循环与常见算法：九九乘法表、累加求和、判断素数。\n\n注意循环变量作用域，避免死循环。',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        int sum = 0;\n        for (int i = 1; i <= 100; i++) {\n            sum += i;\n        }\n        System.out.println(sum);\n    }\n}',
                "exercise": {
                    "description": '计算 1 到 100 的累加和并输出。',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '5050',
                },
            },
        ],
    },
    {
        "id": 5,
        "name": '数组',
        "phase": '第3阶段：方法与数组',
        "steps": [
            {
                "concept": '数组是固定长度的同类型元素集合。\n\n  int[] a = new int[5];\n  int[] b = {1, 2, 3};\n  a.length  // 长度是属性不是方法\n\n二维数组：\n  int[][] m = new int[3][4];\n  int[][] n = {{1,2},{3,4}};\n\n工具类 java.util.Arrays：sort、toString、fill、copyOf',
                "example": 'import java.util.Arrays;\n\npublic class Main {\n    public static void main(String[] args) {\n        int[] a = {5, 2, 8, 1};\n        Arrays.sort(a);\n        System.out.println(Arrays.toString(a));\n        System.out.println("长度=" + a.length);\n        int sum = 0;\n        for (int x : a) sum += x;\n        System.out.println("和=" + sum);\n    }\n}',
                "exercise": {
                    "description": '定义数组 {3, 1, 4, 1, 5}，排序后输出，然后输出元素个数。',
                    "template": 'import java.util.Arrays;\n\npublic class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '[1, 1, 3, 4, 5]\n5',
                },
            },
        ],
    },
    {
        "id": 6,
        "name": '方法定义与调用',
        "phase": '第3阶段：方法与数组',
        "steps": [
            {
                "concept": '方法是类中的函数。\n\n  修饰符 返回类型 方法名(参数列表) { 方法体 }\n\n  public static int add(int a, int b) {\n      return a + b;\n  }\n\n  void 表示无返回值；static 表示属于类而非对象。\n  方法重载：同名不同参数列表。',
                "example": 'public class Main {\n    static int add(int a, int b) {\n        return a + b;\n    }\n    static int add(int a, int b, int c) {\n        return a + b + c;\n    }\n    static void greet(String name) {\n        System.out.println("你好, " + name);\n    }\n    public static void main(String[] args) {\n        System.out.println(add(1, 2));\n        System.out.println(add(1, 2, 3));\n        greet("小明");\n    }\n}',
                "exercise": {
                    "description": '编写方法 max(int a, int b) 返回较大值，在 main 中调用输出。',
                    "template": 'public class Main {\n    static int max(int a, int b) {\n        \n    }\n    public static void main(String[] args) {\n        System.out.println(max(3, 7));\n    }\n}',
                    "sample_input": '',
                    "sample_output": '7',
                },
            },
        ],
    },
    {
        "id": 7,
        "name": '字符串处理',
        "phase": '第4阶段：面向对象编程',
        "steps": [
            {
                "concept": 'String 是不可变对象，常用方法：\n\n  length()           长度\n  charAt(i)          取字符\n  substring(a, b)    截取 [a,b)\n  indexOf(s)         查找位置\n  toUpperCase()/toLowerCase()\n  trim()             去首尾空格\n  replace(a, b)      替换\n  split(regex)       分割成数组\n  equals()/equalsIgnoreCase()\n\n频繁拼接用 StringBuilder。',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        String s = "  Hello World  ";\n        System.out.println(s.trim().length());\n        System.out.println(s.trim().toUpperCase());\n        System.out.println(s.trim().substring(0, 5));\n        String[] parts = "a,b,c".split(",");\n        System.out.println(parts.length);\n        StringBuilder sb = new StringBuilder();\n        for (int i = 1; i <= 3; i++) sb.append(i);\n        System.out.println(sb.toString());\n    }\n}',
                "exercise": {
                    "description": '把字符串 "hello" 反转后输出（提示：用 StringBuilder.reverse()）。',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        String s = "hello";\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": 'olleh',
                },
            },
        ],
    },
    {
        "id": 8,
        "name": '类与对象',
        "phase": '第4阶段：面向对象编程',
        "steps": [
            {
                "concept": 'class 定义类，new 创建对象。\n\n  public class Person {\n      String name;        // 属性\n      int age;\n      Person(String n, int a) {   // 构造方法\n          name = n; age = a;\n      }\n      void say() {               // 方法\n          System.out.println(name);\n      }\n  }\n\n构造方法与类同名，无返回值。this 指代当前对象。',
                "example": 'public class Main {\n    static class Person {\n        String name;\n        int age;\n        Person(String name, int age) {\n            this.name = name;\n            this.age = age;\n        }\n        void introduce() {\n            System.out.println("我叫" + name + "，今年" + age + "岁");\n        }\n    }\n    public static void main(String[] args) {\n        Person p = new Person("小明", 18);\n        p.introduce();\n    }\n}',
                "exercise": {
                    "description": '定义类 Dog，有属性 name 和 age，方法 bark() 输出 "XXX在叫"。创建对象并调用。',
                    "template": 'public class Main {\n    static class Dog {\n        String name;\n        int age;\n        Dog(String name, int age) {\n            this.name = name;\n            this.age = age;\n        }\n        void bark() {\n            \n        }\n    }\n    public static void main(String[] args) {\n        Dog d = new Dog("旺财", 2);\n        d.bark();\n    }\n}',
                    "sample_input": '',
                    "sample_output": '旺财在叫',
                },
            },
        ],
    },
    {
        "id": 9,
        "name": '封装与继承',
        "phase": '第4阶段：面向对象编程',
        "steps": [
            {
                "concept": '封装：属性用 private，通过 getter/setter 访问。\n\n  private int age;\n  public int getAge() { return age; }\n  public void setAge(int a) { if (a > 0) age = a; }\n\n继承：class 子类 extends 父类，用 super 调用父类。\n  Java 单继承，所有类默认继承 Object。',
                "example": 'public class Main {\n    static class Animal {\n        protected String name;\n        Animal(String name) { this.name = name; }\n        void speak() { System.out.println(name + "发出声音"); }\n    }\n    static class Dog extends Animal {\n        Dog(String name) { super(name); }\n        @Override\n        void speak() { System.out.println(name + "汪汪叫"); }\n    }\n    public static void main(String[] args) {\n        new Animal("动物").speak();\n        new Dog("旺财").speak();\n    }\n}',
                "exercise": {
                    "description": '定义父类 Shape 有方法 area() 返回 0，子类 Circle 继承并重写 area() 返回 3.14*r*r。',
                    "template": 'public class Main {\n    static class Shape {\n        double area() { return 0; }\n    }\n    static class Circle extends Shape {\n        double r;\n        Circle(double r) { this.r = r; }\n        @Override\n        double area() {\n            \n        }\n    }\n    public static void main(String[] args) {\n        System.out.println(new Circle(1).area());\n    }\n}',
                    "sample_input": '',
                    "sample_output": '3.14',
                },
            },
        ],
    },
    {
        "id": 10,
        "name": '接口与多态',
        "phase": '第4阶段：面向对象编程',
        "steps": [
            {
                "concept": '接口定义行为规范：\n\n  interface Flyable {\n      void fly();          // 抽象方法\n  }\n  class Bird implements Flyable {\n      public void fly() { ... }\n  }\n\n多态：父类引用指向子类对象，调用时执行子类实现。\n  Animal a = new Dog();\n  a.speak();   // 调用 Dog 的 speak',
                "example": 'public class Main {\n    interface Shape { double area(); }\n    static class Rect implements Shape {\n        double w, h;\n        Rect(double w, double h) { this.w = w; this.h = h; }\n        public double area() { return w * h; }\n    }\n    static class Circle implements Shape {\n        double r;\n        Circle(double r) { this.r = r; }\n        public double area() { return Math.PI * r * r; }\n    }\n    public static void main(String[] args) {\n        Shape[] shapes = { new Rect(2, 3), new Circle(1) };\n        for (Shape s : shapes) {\n            System.out.println(s.area());\n        }\n    }\n}',
                "exercise": {
                    "description": '定义接口 Animal，包含方法 String sound()；类 Cat 和 Dog 分别实现它，返回“喵”和“汪”。\n在 main 中用 Animal 类型的变量指向一个 Cat 对象，调用 sound() 并输出。\n\n输出：喵',
                    "template": 'public class Main {\n    interface Animal { void sound(); }\n    static class Cat implements Animal {\n        public void sound() {\n            \n        }\n    }\n    public static void main(String[] args) {\n        new Cat().sound();\n    }\n}',
                    "sample_input": '',
                    "sample_output": '喵',
                },
            },
        ],
    },
    {
        "id": 11,
        "name": '集合框架',
        "phase": '第5阶段：集合与异常',
        "steps": [
            {
                "concept": '集合框架是 Java 的容器体系。\n\n  List（有序可重复）：ArrayList、LinkedList\n  Set（不可重复）：HashSet、TreeSet\n  Map（键值对）：HashMap、TreeMap\n\n  import java.util.*;\n  List<String> list = new ArrayList<>();\n  list.add("a"); list.get(0); list.size();\n  Map<String,Integer> map = new HashMap<>();\n  map.put("a", 1); map.get("a"); map.containsKey("a");',
                "example": 'import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        List<Integer> nums = new ArrayList<>();\n        nums.add(5);\n        nums.add(2);\n        nums.add(8);\n        Collections.sort(nums);\n        System.out.println(nums);\n        Map<String, Integer> freq = new HashMap<>();\n        for (String w : new String[]{"a", "b", "a"}) {\n            freq.put(w, freq.getOrDefault(w, 0) + 1);\n        }\n        System.out.println(freq.get("a"));\n    }\n}',
                "exercise": {
                    "description": '用 ArrayList 存储 {5,2,8}，排序后输出，并输出元素个数。',
                    "template": 'import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '[2, 5, 8]\n3',
                },
            },
        ],
    },
    {
        "id": 12,
        "name": '异常处理',
        "phase": '第5阶段：集合与异常',
        "steps": [
            {
                "concept": '异常处理结构：\n\n  try {\n      可能出错的代码\n  } catch (ExceptionType e) {\n      处理\n  } finally {\n      一定执行\n  }\n\n常见异常：ArithmeticException、NullPointerException、\n  ArrayIndexOutOfBoundsException、NumberFormatException\n\nthrow 抛出异常，throws 声明异常。',
                "example": 'public class Main {\n    public static void main(String[] args) {\n        try {\n            int a = 10 / 0;\n        } catch (ArithmeticException e) {\n            System.out.println("除零错误");\n        } finally {\n            System.out.println("结束");\n        }\n        try {\n            int n = Integer.parseInt("abc");\n        } catch (NumberFormatException e) {\n            System.out.println("格式错误");\n        }\n    }\n}',
                "exercise": {
                    "description": '用 try/catch 捕获除零异常，输出"除零错误"。',
                    "template": 'public class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '除零错误',
                },
            },
        ],
    },
    {
        "id": 13,
        "name": '综合实战 - 学生成绩管理',
        "phase": '第5阶段：集合与异常',
        "steps": [
            {
                "concept": '综合运用类、集合、异常：\n\n  1. 定义 Student 类（姓名、成绩）\n  2. 用 ArrayList 或 HashMap 存储\n  3. 实现添加、查询、统计平均分\n  4. 处理非法输入',
                "example": 'import java.util.*;\n\npublic class Main {\n    static class Student {\n        String name;\n        int score;\n        Student(String n, int s) { name = n; score = s; }\n    }\n    public static void main(String[] args) {\n        List<Student> list = new ArrayList<>();\n        list.add(new Student("小明", 90));\n        list.add(new Student("小红", 80));\n        int sum = 0;\n        for (Student s : list) sum += s.score;\n        System.out.println("平均分:" + sum / list.size());\n        System.out.println("人数:" + list.size());\n    }\n}',
                "exercise": {
                    "description": '用 List 存两个学生成绩 90 和 80，输出平均分和人数。',
                    "template": 'import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '平均分:85\n人数:2',
                },
            },
        ],
    },
]

PHASES_JAVA = ['第1阶段：Java基础入门', '第2阶段：控制流程', '第3阶段：方法与数组', '第4阶段：面向对象编程', '第5阶段：集合与异常']
